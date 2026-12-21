"""La sesión de entreno: lo que pasa entre «Empezar» y «Terminar».

Este módulo es el arreglo de las dos quejas que llegaban de la gente que usa la
app: «el historial no se guarda bien» y «a veces no puedo pasar al siguiente
ejercicio». Las dos venían del mismo diseño: las series vivían en un borrador
hasta que se pulsaba Guardar en cada ejercicio; lo sugerido no contaba si no se
«confirmaba»; un ejercicio guardado ya no admitía otra serie; y Siguiente
dependía de todo eso. Mucha lógica correcta que, desde fuera, perdía entrenos.

La regla nueva cabe en una línea:

    marcar una serie la escribe en el historial, al momento

- **Cada ✓ guarda.** Al marcar o desmarcar una serie, el ejercicio entero se
  reescribe en `entrenos` con `replace_workout` (un upsert por fecha y
  ejercicio). No hay botón Guardar que olvidar, ni nada «sin confirmar».
- **Lo sugerido es una pista, no un dato.** El peso y las repeticiones que
  propone la app van como `*_sug`. Si marcas una serie con el campo vacío, se
  entiende que hiciste lo propuesto y se copia; si escribes otra cosa, manda lo
  que escribiste. Nada llega al historial sin un ✓.
- **Moverse nunca está bloqueado.** `ir_a` acepta cualquier índice válido.
- **El borrador es solo comodidad.** Se guarda en una preferencia en cada
  cambio para que, si Android mata la app, vuelvas a la misma pantalla con lo
  tecleado. Lo importante (las series marcadas) ya está en la base de datos.

Sin Flet y sin abrir la base por su cuenta: recibe un `Storage`, así que todo se
prueba sin app (`tests/test_sesion.py`).
"""

from __future__ import annotations

import contextlib
import json
import time
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, timedelta
from typing import Any

from data import Routine, TrainingDay, active_routine
from exercises import exercise_key
from set_types import SetType, rest_seconds_for_phase
from storage import WorkoutEntry

#: Preferencia que guarda la sesión en curso (JSON).
SESION_PREF = "sesion_v2"

#: Una sesión abierta hace más de esto se da por abandonada al arrancar.
#: Las series marcadas ya están en el historial: solo se pierde lo tecleado.
CADUCA_S = 16 * 3600

#: Series por defecto cuando el plan no dice cuántas.
SERIES_POR_DEFECTO = 3


# ── Números ──────────────────────────────────────────────────────────────────


def leer_peso(texto: Any) -> float | None:
    """«62,5» → 62.5. Vacío o basura → None. Nunca negativo."""
    if texto is None:
        return None
    t = str(texto).strip().replace(",", ".").replace("kg", "").strip()
    if not t:
        return None
    try:
        valor = float(t)
    except ValueError:
        return None
    if valor != valor or valor < 0 or valor > 1000:
        return None
    return valor


def leer_reps(texto: Any) -> int | None:
    """«12» → 12. Vacío, cero o basura → None."""
    if texto is None:
        return None
    t = str(texto).strip()
    if not t:
        return None
    try:
        valor = int(float(t.replace(",", ".")))
    except ValueError:
        return None
    if valor <= 0 or valor > 999:
        return None
    return valor


def fmt_peso(valor: float | None) -> str:
    """62.5 → «62,5»; 60.0 → «60»; None → «»."""
    if valor is None:
        return ""
    texto = f"{valor:.2f}".rstrip("0").rstrip(".")
    return texto.replace(".", ",")


def _peso_guardado(serie: dict) -> str:
    """El peso de una serie del historial como texto; sin peso (0), vacío.

    Una serie de peso corporal se guarda con `weight: 0`: al reabrirla tiene
    que verse como la dejaste, con el campo vacío, no «0 kg».
    """
    return fmt_peso(leer_peso(serie.get("weight")) or None)


# ── Modelo ───────────────────────────────────────────────────────────────────


@dataclass
class Serie:
    peso: str = ""
    reps: str = ""
    hecha: bool = False
    tipo: str = SetType.NORMAL.value
    peso_sug: str = ""
    reps_sug: str = ""

    def peso_final(self) -> float | None:
        return leer_peso(self.peso) if self.peso.strip() else leer_peso(self.peso_sug)

    def reps_final(self) -> int | None:
        return leer_reps(self.reps) if self.reps.strip() else leer_reps(self.reps_sug)

    def como_dict(self) -> dict:
        """La serie tal como se guarda en `entrenos.series`."""
        fila: dict[str, Any] = {"weight": self.peso_final() or 0.0, "reps": self.reps_final()}
        if self.tipo and self.tipo != SetType.NORMAL.value:
            fila["type"] = self.tipo
        return fila


@dataclass
class EjercicioSesion:
    clave: str  # lo que se guarda (exercise_key)
    raw: str  # la línea de la rutina, con su esquema entre corchetes
    series: list[Serie] = field(default_factory=list)
    objetivo: str = ""  # «3×10-12», para enseñar
    nota: str = ""
    motivo: str = ""  # por qué se propone ese peso, en una frase

    @property
    def hechas(self) -> int:
        return sum(1 for s in self.series if s.hecha)

    @property
    def completo(self) -> bool:
        return bool(self.series) and all(s.hecha for s in self.series)


@dataclass
class Sesion:
    rutina: str
    fase: int
    dia: str  # TrainingDay.name: lo que va a `entrenos.grupo`
    dia_idx: int
    fecha: str  # ISO: el día que se entrenó
    inicio: float
    ejercicios: list[EjercicioSesion]
    actual: int = 0
    libre: bool = False
    #: Lo que ya había hoy en el historial al abrir (clave → fila), para que
    #: «Descartar» deje el día como estaba y no borre un entreno ya terminado.
    previas: dict[str, dict] = field(default_factory=dict)

    # ── navegación ──
    def ir_a(self, idx: int) -> int:
        """Cambia de ejercicio. Nunca se bloquea: fuera de rango se ajusta."""
        if not self.ejercicios:
            self.actual = 0
        else:
            self.actual = max(0, min(int(idx), len(self.ejercicios) - 1))
        return self.actual

    def siguiente(self) -> int:
        return self.ir_a(self.actual + 1)

    def anterior(self) -> int:
        return self.ir_a(self.actual - 1)

    @property
    def es_ultimo(self) -> bool:
        return self.actual >= len(self.ejercicios) - 1

    @property
    def ejercicio(self) -> EjercicioSesion | None:
        if 0 <= self.actual < len(self.ejercicios):
            return self.ejercicios[self.actual]
        return None

    # ── cuentas ──
    @property
    def series_hechas(self) -> int:
        return sum(e.hechas for e in self.ejercicios)

    @property
    def series_totales(self) -> int:
        return sum(len(e.series) for e in self.ejercicios)

    @property
    def ejercicios_hechos(self) -> int:
        return sum(1 for e in self.ejercicios if e.hechas)

    def volumen(self) -> float:
        total = 0.0
        for e in self.ejercicios:
            for s in e.series:
                if s.hecha and s.tipo != SetType.WARMUP.value:
                    total += (s.peso_final() or 0) * (s.reps_final() or 0)
        return total

    def minutos(self, ahora: float | None = None) -> int:
        return max(0, int(((ahora or time.time()) - self.inicio) // 60))

    def siguiente_pendiente(self) -> int | None:
        """El primer ejercicio, a partir del actual, con series sin marcar."""
        n = len(self.ejercicios)
        for paso in range(1, n + 1):
            i = (self.actual + paso) % n
            if not self.ejercicios[i].completo:
                return i
        return None

    # ── JSON ──
    def a_json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=False)

    @staticmethod
    def de_json(texto: str) -> Sesion | None:
        try:
            d = json.loads(texto)
            ejercicios = [
                EjercicioSesion(
                    clave=e["clave"],
                    raw=e.get("raw", e["clave"]),
                    series=[Serie(**s) for s in e.get("series", [])],
                    objetivo=e.get("objetivo", ""),
                    nota=e.get("nota", ""),
                    motivo=e.get("motivo", ""),
                )
                for e in d.get("ejercicios", [])
            ]
            return Sesion(
                rutina=d["rutina"],
                fase=int(d["fase"]),
                dia=d["dia"],
                dia_idx=int(d.get("dia_idx", 0)),
                fecha=d["fecha"],
                inicio=float(d["inicio"]),
                ejercicios=ejercicios,
                actual=int(d.get("actual", 0)),
                libre=bool(d.get("libre", False)),
                # Hasta la 1.3.0 no decían de qué día eran: del que tenía la sesión al guardarse.
                previas={
                    c: {"fecha": d["fecha"], **p} for c, p in (d.get("previas") or {}).items()
                },
            )
        except (ValueError, KeyError, TypeError):
            return None


# ── Sugerencias ──────────────────────────────────────────────────────────────


def _fase(rutina: Routine, fase_id: int):
    return next((p for p in rutina.phases if p.id == fase_id), None)


def _motivo(rec: Any) -> str:
    """Por qué ese peso, en una frase corta. Vacío si no hay historial en que basarse."""
    from progression import RESET_AFTER_DAYS, Action, SchemeKind

    if rec.weight is None:
        return ""
    peso = f"{fmt_peso(rec.weight)} kg"
    dias = rec.days_since or 0
    if rec.action is Action.ADD_WEIGHT:
        porque = "la última vez llegaste a todas las repeticiones"
        if rec.scheme.kind is SchemeKind.PYRAMID:
            return f"Sube un poco el peso en cada serie: {porque}."
        if not any(leer_peso(s.get("weight")) for s in rec.last_sets):
            return f"Añade {peso} de lastre: {porque}."
        return f"Sube a {peso}: {porque}."
    if rec.action is Action.BACK_OFF:
        if dias >= RESET_AFTER_DAYS:
            return f"Vuelves después de {dias} días: empieza con {peso}."
        return f"Baja a {peso}: llevas dos sesiones sin llegar a las repeticiones."
    if rec.action is Action.HOLD_STALE:
        return f"Mismo peso: han pasado {dias} días desde la última vez."
    if rec.action is Action.HOLD_DELOAD:
        return "Semana de descarga: mismo peso, menos series."
    if rec.action is Action.REPEAT:
        if rec.scheme.kind in (SchemeKind.RANGE, SchemeKind.FIXED) and rec.scheme.reps_high:
            return f"Mismo peso: súbelo cuando hagas {rec.scheme.reps_high} en todas las series."
        return "Mismo peso que la última vez: busca alguna repetición más."
    return ""


def _plan_series(raw: str, fase: Any, store: Any, fecha: date) -> tuple[list[Serie], str, str]:
    """Las filas con las que abre un ejercicio: cuántas, de qué tipo, qué pista.

    El número de series y su tipo salen del plan (`session_plan`); el peso
    sugerido, de la progresión (`progression`), y si no la hay, de la última
    vez. Todo envuelto: una sugerencia que falla nunca impide entrenar.
    """
    clave = exercise_key(raw)
    filas: list[Serie] = []
    objetivo = motivo = ""
    try:
        from session_plan import plan_sets

        ultima = store.get_last_sets(clave, before=fecha)
        plan = plan_sets(raw, fase, last_session=ultima)
        objetivo = plan.scheme.label() if plan.scheme.is_known() else ""
        for p in plan.proposals:
            reps = ""
            if p.reps_high is not None:
                reps = str(p.reps_high if p.reps_low is None else p.reps_low)
            filas.append(Serie(tipo=p.set_type.value, reps_sug=reps))
    except Exception:
        ultima = None
    if not filas:
        filas = [Serie() for _ in range(SERIES_POR_DEFECTO)]

    # Peso sugerido: la recomendación de progresión, fila a fila si la da.
    try:
        from progression import recommend_from_store

        rec = recommend_from_store(store, raw, phase=fase, today=fecha)
        por_fila = {t.index: t for t in rec.per_set}
        trabajo = 0
        for s in filas:
            if s.tipo == SetType.WARMUP.value:
                continue
            t = por_fila.get(trabajo)
            peso = t.weight if t and t.weight is not None else rec.weight
            if peso is not None:
                s.peso_sug = fmt_peso(peso)
            if t and t.reps_low is not None and not s.reps_sug:
                s.reps_sug = str(t.reps_low)
            trabajo += 1
        motivo = _motivo(rec)
    except Exception:
        pass

    # Sin recomendación: la última vez, serie a serie.
    if ultima and not any(s.peso_sug for s in filas):
        previas = [x for x in ultima if isinstance(x, dict)]
        for i, s in enumerate(filas):
            if i < len(previas):
                s.peso_sug = s.peso_sug or _peso_guardado(previas[i])
                s.reps_sug = s.reps_sug or (str(previas[i].get("reps") or "") or "")
    return filas, objetivo, motivo


def _series_guardadas(sets: list[dict]) -> list[Serie]:
    """Filas de `entrenos` de hoy → series ya marcadas (para retomar)."""
    out = []
    for x in sets or []:
        if not isinstance(x, dict):
            continue
        out.append(
            Serie(
                peso=_peso_guardado(x),
                reps=str(x.get("reps") or ""),
                hecha=True,
                tipo=str(x.get("type") or SetType.NORMAL.value),
            )
        )
    return out


def nueva_sesion(
    store: Any,
    dia: TrainingDay,
    *,
    fase_id: int,
    dia_idx: int,
    rutina: Routine | None = None,
    fecha: date | None = None,
    libre: bool = False,
) -> Sesion:
    """Abre la sesión de un día del plan.

    Si hoy ya hay filas de alguno de esos ejercicios (entrenaste, cerraste y
    vuelves), entran como series hechas: la sesión es la verdad del día y lo
    que marques después las reescribe juntas, sin duplicar.
    """
    rutina = rutina or active_routine()
    fecha = fecha or date.today()
    fase = _fase(rutina, fase_id)
    hoy_rows: dict[str, dict] = {}
    try:
        for w in store.get_workouts_on(fecha):
            hoy_rows.setdefault(
                w.exercise,
                {
                    "sets": list(w.sets or []),
                    "note": w.note or "",
                    "grupo": w.muscle_group,
                    "fase": w.phase,
                    "fecha": w.date,
                },
            )
    except Exception:
        pass

    ejercicios = []
    for raw in dia.exercises:
        clave = exercise_key(raw)
        series, objetivo, motivo = _plan_series(raw, fase, store, fecha)
        nota = ""
        if clave in hoy_rows:
            hechas = _series_guardadas(hoy_rows[clave]["sets"])
            series = hechas + series[len(hechas) :]
            nota = hoy_rows[clave]["note"]
        ejercicios.append(
            EjercicioSesion(
                clave=clave, raw=raw, series=series, objetivo=objetivo, nota=nota, motivo=motivo
            )
        )
    return Sesion(
        rutina=rutina.id,
        fase=fase_id,
        dia=dia.name,
        dia_idx=dia_idx,
        fecha=fecha.isoformat(),
        inicio=time.time(),
        ejercicios=ejercicios,
        libre=libre,
        previas=hoy_rows,
    )


def anadir_ejercicio(store: Any, sesion: Sesion, raw: str) -> int:
    """Mete un ejercicio más al final (o lo encuentra si ya está). Devuelve su índice."""
    clave = exercise_key(raw)
    for i, e in enumerate(sesion.ejercicios):
        if e.clave == clave:
            return i
    rutina = active_routine()
    fecha = date.fromisoformat(sesion.fecha)
    series, objetivo, motivo = _plan_series(raw, _fase(rutina, sesion.fase), store, fecha)
    nota = ""
    # Si hoy ya tiene fila (otro entreno de hoy), se retoma: marcar aquí
    # reescribe esa fila, así que tiene que empezar con lo que ya tenía.
    try:
        ya = next((w for w in store.get_workouts_on(sesion.fecha) if w.exercise == clave), None)
    except Exception:
        ya = None
    if ya is not None:
        hechas = _series_guardadas(ya.sets)
        series = hechas + series[len(hechas) :]
        nota = ya.note or ""
        sesion.previas.setdefault(
            clave,
            {
                "sets": list(ya.sets or []),
                "note": nota,
                "grupo": ya.muscle_group,
                "fase": ya.phase,
                "fecha": ya.date,
            },
        )
    sesion.ejercicios.append(
        EjercicioSesion(
            clave=clave, raw=raw, series=series, objetivo=objetivo, nota=nota, motivo=motivo
        )
    )
    return len(sesion.ejercicios) - 1


def sustitutos(sesion: Sesion, idx: int) -> list[Any]:
    """Ejercicios que valen por el de `idx` (máquina ocupada), sin los que ya están hoy.

    Solo los que la app sabe enseñar: quien cambia a uno que no conoce necesita ver cómo se hace.
    """
    from movimiento import ruta_clip
    from substitutions import alternatives

    en_sesion = {e.clave for e in sesion.ejercicios}
    return [
        a
        for a in alternatives(sesion.ejercicios[idx].clave, limit=0)
        if a.key not in en_sesion and ruta_clip(a.key)
    ]


def sustituir(store: Any, sesion: Sesion, idx: int, clave: str) -> int:
    """Cambia el ejercicio `idx` por `clave`, con las mismas series del plan. Devuelve su índice.

    Lo hecho no se toca: si el original ya tiene series marcadas (o filas de
    antes en el historial de hoy), se queda con ellas y el sustituto entra
    detrás con las que faltaban.
    """
    from substitutions import swap_prescription

    original = sesion.ejercicios[idx]
    if any(e.clave == clave for e in sesion.ejercicios):
        raise ValueError(f"{clave} ya está en el entreno")
    k = anadir_ejercicio(store, sesion, swap_prescription(original.raw, clave))
    nuevo = sesion.ejercicios.pop(k)
    if original.hechas or original.clave in sesion.previas:
        faltan = sum(1 for s in original.series if not s.hecha)
        original.series = [s for s in original.series if s.hecha]
        if faltan and not nuevo.hechas:
            nuevo.series = nuevo.series[-faltan:]
        if original.series:
            sesion.ejercicios.insert(idx + 1, nuevo)
            idx += 1
        else:  # desmarcado del todo: «Descartar» lo recupera de `previas`
            sesion.ejercicios[idx] = nuevo
    else:
        sesion.ejercicios[idx] = nuevo
    sesion.ir_a(idx)
    guardar_borrador(store, sesion)
    return idx


# ── Cambios (cada uno deja la base y el borrador al día) ─────────────────────


class SerieInvalida(ValueError):
    """Una serie que no se puede marcar: le faltan las repeticiones."""


def guardar_ejercicio(store: Any, sesion: Sesion, idx: int) -> int:
    """Escribe en `entrenos` las series hechas del ejercicio `idx`.

    Con series hechas → `replace_workout` (una fila por fecha y ejercicio).
    Sin ninguna → se borra la fila de ese día, si la había.
    Devuelve cuántas series quedaron guardadas. Los fallos de la base suben:
    la pantalla los enseña en vez de fingir que se guardó.
    """
    e = sesion.ejercicios[idx]
    hechas = [s.como_dict() for s in e.series if s.hecha and s.reps_final()]
    if not hechas:
        store.delete_workout_on(sesion.fecha, e.clave)
        return 0
    store.replace_workout(
        WorkoutEntry(
            date=sesion.fecha,
            exercise=e.clave,
            muscle_group=sesion.dia,
            phase=sesion.fase,
            sets=hechas,
            note=e.nota.strip() or None,
        )
    )
    return len(hechas)


def marcar(store: Any, sesion: Sesion, idx: int, j: int) -> bool:
    """Marca o desmarca la serie `j` del ejercicio `idx`. Devuelve si quedó hecha.

    Al marcar, un campo vacío toma la sugerencia (hiciste lo propuesto). Si no
    hay repeticiones ni sugeridas, no se puede marcar: `SerieInvalida`.
    """
    s = sesion.ejercicios[idx].series[j]
    if s.hecha:
        s.hecha = False
    else:
        if s.reps_final() is None:
            raise SerieInvalida("Pon las repeticiones de la serie.")
        if not s.peso.strip() and s.peso_sug:
            s.peso = s.peso_sug
        if not s.reps.strip() and s.reps_sug:
            s.reps = s.reps_sug
        s.hecha = True
        _proponer_peso(sesion.ejercicios[idx], j)
    guardar_ejercicio(store, sesion, idx)
    guardar_borrador(store, sesion)
    return s.hecha


def _proponer_peso(e: EjercicioSesion, j: int) -> None:
    """Lo que acabas de levantar es la mejor pista para las series que faltan.

    Solo toca las pendientes del mismo tipo que no tienen nada escrito: un
    calentamiento no propone peso a la serie efectiva, ni al revés. Y solo las
    que proponían lo mismo que esta (o nada): en una rampa o una pirámide cada
    peldaño tiene su peso, y marcar el primero no puede aplanarla.
    """
    hecha = e.series[j]
    if not hecha.peso.strip():
        return
    for s in e.series[j + 1 :]:
        pendiente = not s.hecha and not s.peso.strip() and s.tipo == hecha.tipo
        if pendiente and s.peso_sug in ("", hecha.peso_sug):
            s.peso_sug = hecha.peso


def editar(store: Any, sesion: Sesion, idx: int, j: int, campo: str, valor: str) -> None:
    """Cambia el peso o las reps de una serie. Si ya estaba hecha, reescribe."""
    s = sesion.ejercicios[idx].series[j]
    if campo not in ("peso", "reps"):
        raise ValueError(campo)
    setattr(s, campo, valor or "")
    if s.hecha:
        if s.reps_final() is None:
            s.hecha = False
        guardar_ejercicio(store, sesion, idx)
    guardar_borrador(store, sesion)


def anadir_serie(store: Any, sesion: Sesion, idx: int) -> int:
    """Una serie más, copiando la pista de la anterior."""
    e = sesion.ejercicios[idx]
    previa = e.series[-1] if e.series else Serie()
    nueva = Serie(
        tipo=SetType.NORMAL.value,
        peso_sug=previa.peso or previa.peso_sug,
        reps_sug=previa.reps or previa.reps_sug,
    )
    e.series.append(nueva)
    guardar_borrador(store, sesion)
    return len(e.series) - 1


def quitar_serie(store: Any, sesion: Sesion, idx: int, j: int) -> None:
    e = sesion.ejercicios[idx]
    if not (0 <= j < len(e.series)):
        return
    estaba_hecha = e.series[j].hecha
    del e.series[j]
    if estaba_hecha:
        guardar_ejercicio(store, sesion, idx)
    guardar_borrador(store, sesion)


def cambiar_tipo(store: Any, sesion: Sesion, idx: int, j: int) -> str:
    """Normal → calentamiento → drop → al fallo → normal."""
    orden = [t.value for t in (SetType.NORMAL, SetType.WARMUP, SetType.DROPSET, SetType.FAILURE)]
    s = sesion.ejercicios[idx].series[j]
    s.tipo = orden[(orden.index(s.tipo) + 1) % len(orden)] if s.tipo in orden else orden[0]
    if s.hecha:
        guardar_ejercicio(store, sesion, idx)
    guardar_borrador(store, sesion)
    return s.tipo


def anadir_calentamiento(
    store: Any, sesion: Sesion, idx: int, rampa: list[Any], peso: float | None = None
) -> int:
    """Pone delante las series de aproximación de `rampa` (peso y reps), sin marcar.

    Quita las de calentamiento que siguieran sin hacer, para no repetirlas.
    `peso` es hasta donde se calienta: se propone en las series que no tienen ninguno.
    Devuelve cuántas ha puesto.
    """
    e = sesion.ejercicios[idx]
    warm = SetType.WARMUP.value
    resto = [s for s in e.series if s.hecha or s.tipo != warm]
    nuevas = [Serie(tipo=warm, peso_sug=fmt_peso(w.weight), reps_sug=str(w.reps)) for w in rampa]
    for s in resto:
        if peso and s.tipo != warm and not s.hecha and s.peso_final() is None:
            s.peso_sug = fmt_peso(peso)
    e.series = nuevas + resto
    guardar_borrador(store, sesion)
    return len(nuevas)


@dataclass(frozen=True)
class Record:
    """Una marca batida: la frase que se enseña al marcar la serie."""

    clave: str
    texto: str


def record_de_serie(store: Any, sesion: Sesion, idx: int, j: int) -> Record | None:
    """¿La serie `j` recién marcada supera todo lo anterior de ese ejercicio?

    Se compara con los días anteriores y con las otras series de hoy. La
    primera vez no es un récord: hace falta algo que batir. El calentamiento y
    las series sin peso no cuentan.
    """
    from analytics import personal_records

    e = sesion.ejercicios[idx]
    s = e.series[j]
    if not s.hecha or s.tipo == SetType.WARMUP.value or not s.peso_final():
        return None
    try:
        antes = [
            w for w in store.get_exercise_history(e.clave, limit=2000) if w.date < sesion.fecha
        ]
    except Exception:
        return None
    if personal_records(antes, e.clave).max_weight is None:
        return None

    def hoy(series: list[Serie]) -> WorkoutEntry:
        return WorkoutEntry(
            date=sesion.fecha,
            exercise=e.clave,
            muscle_group=sesion.dia,
            phase=sesion.fase,
            sets=[x.como_dict() for x in series],
        )

    otras = [x for k, x in enumerate(e.series) if k != j and x.hecha]
    previo = personal_records([*antes, hoy(otras)], e.clave)
    esta = personal_records([hoy([s])], e.clave)
    marca = f"{fmt_peso(s.peso_final())} kg × {s.reps_final()}"
    if esta.max_weight and esta.max_weight.value > previo.max_weight.value:
        return Record(e.clave, f"¡Récord! {marca}: tu peso más alto.")
    if esta.e1rm and previo.e1rm and esta.e1rm.value > previo.e1rm.value:
        return Record(e.clave, f"¡Récord! {marca}: tu mejor serie.")
    return None


def records_de_sesion(store: Any, sesion: Sesion) -> list[str]:
    """Los ejercicios en los que hoy has batido tu marca de los días anteriores."""
    return [
        e.clave
        for i, e in enumerate(sesion.ejercicios)
        if any(record_de_serie(store, sesion, i, j) for j in range(len(e.series)))
    ]


class FechaOcupada(ValueError):
    """El día elegido ya tiene alguno de estos ejercicios en el historial."""

    def __init__(self, claves: list[str]):
        super().__init__(", ".join(claves))
        self.claves = claves


def mover_fecha(store: Any, sesion: Sesion, nueva: date) -> None:
    """Pasa la sesión, con lo ya marcado, a otro día.

    Hay una fila por día y ejercicio, así que mover sobre un día que ya tiene
    uno de ellos borraría lo de aquel día: en ese caso no se toca nada y sube
    `FechaOcupada`. Primero se escribe el día nuevo y solo después se limpia el
    viejo; si algo falla a medias, el viejo sigue entero.
    """
    vieja, destino = sesion.fecha, nueva.isoformat()
    if destino == vieja:
        return
    claves = {e.clave for e in sesion.ejercicios}
    ocupadas = [w.exercise for w in store.get_workouts_on(destino) if w.exercise in claves]
    if ocupadas:
        raise FechaOcupada(ocupadas)
    con_series = [k for k, e in enumerate(sesion.ejercicios) if e.hechas]
    try:
        sesion.fecha = destino
        for k in con_series:
            guardar_ejercicio(store, sesion, k)
    except Exception:
        for k in con_series:
            with contextlib.suppress(Exception):
                store.delete_workout_on(destino, sesion.ejercicios[k].clave)
        sesion.fecha = vieja
        raise
    for k in con_series:
        store.delete_workout_on(vieja, sesion.ejercicios[k].clave)
    guardar_borrador(store, sesion)


def poner_nota(store: Any, sesion: Sesion, idx: int, nota: str) -> None:
    e = sesion.ejercicios[idx]
    e.nota = (nota or "").strip()
    if e.hechas:
        guardar_ejercicio(store, sesion, idx)
    guardar_borrador(store, sesion)


def descanso_s(sesion: Sesion, idx: int, j: int) -> int:
    """Segundos de descanso tras la serie `j` del ejercicio `idx`."""
    try:
        e = sesion.ejercicios[idx]
        fase = _fase(active_routine(), sesion.fase)
        return int(rest_seconds_for_phase(e.raw, fase, e.series[j].tipo))
    except Exception:
        return 90


# ── Borrador ─────────────────────────────────────────────────────────────────


def guardar_borrador(store: Any, sesion: Sesion) -> None:
    store.set_pref(SESION_PREF, sesion.a_json())


def cargar_borrador(store: Any, ahora: float | None = None) -> Sesion | None:
    """La sesión en curso, o None si no hay, está rota, caducó o es de otra rutina."""
    try:
        texto = store.get_pref(SESION_PREF)
    except Exception:
        return None
    if not texto:
        return None
    sesion = Sesion.de_json(texto)
    if sesion is None:
        return None
    if (ahora or time.time()) - sesion.inicio > CADUCA_S:
        return None
    if sesion.rutina != active_routine().id:
        return None
    return sesion


def cerrar(store: Any) -> None:
    """Termina la sesión: se olvida el borrador. El historial ya está escrito."""
    store.set_pref(SESION_PREF, "")


def olvidar(store: Any, sesion: Sesion, fecha: str, clave: str) -> None:
    """Algo se borró en Historial con el entreno abierto: que no vuelva al marcar otra serie."""
    if sesion.previas.get(clave, {}).get("fecha", sesion.fecha) == fecha:
        sesion.previas.pop(clave, None)
    if fecha == sesion.fecha:
        for e in sesion.ejercicios:
            if e.clave == clave:
                for s in e.series:
                    s.hecha = False
    guardar_borrador(store, sesion)


def descartar(store: Any, sesion: Sesion) -> int:
    """Tira lo de esta sesión y deja el día como estaba al abrirla.

    Lo que se marcó en ella se borra; lo que ya estaba en el historial antes
    (un entreno terminado al que volviste con «Añadir series a hoy») se
    restaura tal cual. Devuelve cuántos ejercicios cambiaron.
    """
    tocados = 0
    for e in sesion.ejercicios:
        if e.hechas and not (
            e.clave in sesion.previas
            and sesion.previas[e.clave].get("fecha", sesion.fecha) == sesion.fecha
        ):
            tocados += store.delete_workout_on(sesion.fecha, e.clave)
    en_sesion = {e.clave for e in sesion.ejercicios}
    for clave, previa in sesion.previas.items():
        # Cada fila vuelve a su día, aunque la sesión se haya movido a otro.
        fecha = previa.get("fecha") or sesion.fecha
        sets = list(previa.get("sets") or [])
        ahora = next((w for w in store.get_workouts_on(fecha) if w.exercise == clave), None)
        if ahora is not None and clave not in en_sesion:
            continue  # de otro entreno del día: aquí no se tocó
        store.replace_workout(
            WorkoutEntry(
                date=fecha,
                exercise=clave,
                muscle_group=previa.get("grupo") or sesion.dia,
                phase=previa.get("fase") or sesion.fase,
                sets=sets,
                note=previa.get("note") or None,
            )
        )
        tocados += 1
    cerrar(store)
    return tocados


# ── Qué toca hoy ─────────────────────────────────────────────────────────────

#: La fase que el usuario fijó a mano en Plan. Vacía = la calcula el programa.
FASE_PREF = "fase_manual"

#: El día en que se eligió el plan o se volvió a empezar: lo anterior no cuenta para saber qué día toca.
DESDE_PREF = "plan_desde"


def fase_actual(store: Any, rutina: Routine | None = None) -> int:
    """La fase en la que estás: la que fijaste a mano, la del calendario, o la primera."""
    rutina = rutina or active_routine()
    ids = [p.id for p in rutina.phases]
    if not ids:
        return 1
    try:
        raw = store.get_pref(FASE_PREF)
        if raw and int(raw) in ids:
            return int(raw)
    except (ValueError, TypeError, Exception):
        pass
    try:
        from program_week import current_program_week

        semana = current_program_week(store, routine=rutina)
        if semana.phase is not None and semana.phase.id in ids:
            return semana.phase.id
    except Exception:
        pass
    return ids[0]


def fijar_fase(store: Any, fase_id: int | None) -> None:
    store.set_pref(FASE_PREF, "" if fase_id is None else str(int(fase_id)))


def empezar_programa(store: Any, hoy: date | None = None) -> None:
    """El plan recién elegido empieza en su semana 1, aunque ya haya historial de otros.

    Cuenta desde el lunes de esta semana; de viernes a domingo, desde el lunes que viene, para no gastar la
    semana 1 en los días que quedan.
    """
    from program_week import restart_date, set_program_start

    hoy = hoy or date.today()
    set_program_start(store, restart_date(hoy + timedelta(days=3)), routine=active_routine())
    store.set_pref(DESDE_PREF, hoy.isoformat())


def semana_del_plan(store: Any, rutina: Routine | None = None) -> str:
    """«Semana 3 de 12», o vacío si no se sabe, ya acabó o la fase se fijó a mano."""
    from program_week import current_program_week

    try:
        if store.get_pref(FASE_PREF):
            return ""
        s = current_program_week(store, routine=rutina or active_routine())
        if s.phase is not None and s.week and s.total_weeks:
            return f"Semana {s.week} de {s.total_weeks}"
    except Exception:
        pass
    return ""


def dia_siguiente(store: Any, fase_id: int, rutina: Routine | None = None) -> int:
    """El índice del día que toca: el que sigue al último entrenado de esta fase.

    Las rutinas van en orden (Día 1, 2, 3, 1, 2, 3…). Se mira la fila más
    reciente del historial cuyo grupo sea un día de esta fase y se devuelve el
    siguiente, también si ese día fue hoy (`hecho_hoy` lo cuenta aparte).
    Sin historial desde que se eligió el plan, el Día 1.
    """
    rutina = rutina or active_routine()
    dias = rutina.days_for_phase(fase_id)
    if not dias:
        return 0
    nombres = [d.name for d in dias]
    try:
        filas = store.get_all()
    except Exception:
        return 0
    desde = store.get_pref(DESDE_PREF) or ""
    for w in filas:  # get_all viene de la más reciente a la más antigua
        if w.date < desde:
            break
        if w.muscle_group in nombres:
            return (nombres.index(w.muscle_group) + 1) % len(dias)
    return 0


def hecho_hoy(store: Any, fase_id: int, rutina: Routine | None = None) -> int | None:
    """El índice del día de esta fase que ya entrenaste hoy, o None.

    Con él, Hoy dice «ya entrenaste» y propone el siguiente para la próxima
    vez, en vez de volver a ofrecer el mismo día recién terminado.
    """
    rutina = rutina or active_routine()
    nombres = [d.name for d in rutina.days_for_phase(fase_id)]
    try:
        filas = store.get_workouts_on(date.today().isoformat())
    except Exception:
        return None
    for w in reversed(filas):
        if w.muscle_group in nombres:
            return nombres.index(w.muscle_group)
    return None


def resumen_fecha(iso: str) -> str:
    """«jue 12 dic» para una fecha ISO."""
    from dates import day_name, month_name

    try:
        d = datetime.fromisoformat(iso).date()
    except ValueError:
        return iso
    return f"{day_name(d.weekday())[:3]} {d.day} {month_name(d.month - 1)[:3]}"
