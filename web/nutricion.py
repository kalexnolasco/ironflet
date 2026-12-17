"""La guía de comida de un plan, solo en la web: la app es de entrenar y no lleva nutrición.

Todo va por kilo de peso, sin datos de nadie. Las cifras son las de Iraki et al. 2019 (Sports 7(7):154) para quien
entrena con pesas y quiere ganar músculo.
"""

FUENTE = "https://pmc.ncbi.nlm.nih.gov/articles/PMC6680710/"

SAIYAJIN = f"""<section class="progresar" id="comida">
  <h2>Qué comer en estas 12 semanas</h2>
  <p class="nota">El plan es para ganar músculo con poca grasa, así que se come un poco más de lo que se gasta. Las
  cantidades son por kilo de tu peso y por día.</p>
  <div class="reglas">
    <div><h3>Calorías</h3><p>Un 10 % por encima de lo que te mantiene. Para saber cuánto es, apunta lo que comes y tu
    peso dos semanas: si el peso no cambia, eso es lo que te mantiene.</p></div>
    <div><h3>Proteína</h3><p><b>1,6-2,2 g por kilo.</b> Repartida en 3-6 comidas: carne, pescado, huevos, lácteos,
    legumbres o tofu.</p></div>
    <div><h3>Grasa</h3><p><b>0,5-1,5 g por kilo.</b> Aceite de oliva, frutos secos, pescado azul.</p></div>
    <div><h3>Hidratos</h3><p><b>El resto de las calorías</b>, al menos 3-5 g por kilo. Arroz, patata, pasta, avena, pan y
    fruta, sobre todo cerca del entreno.</p></div>
  </div>
  <h2>Cómo ajustarla</h2>
  <div class="reglas">
    <div><h3>Semanas 1-5 y 7-11</h3><p>Busca subir entre un 0,25 y un 0,5 % de tu peso por semana. Pésate varios días y
    compara la media de cada semana, no un día suelto.</p></div>
    <div><h3>Si subes más rápido</h3><p>Dos semanas seguidas por encima, o la cintura crece: quita unas 150 kcal, de los
    hidratos.</p></div>
    <div><h3>Si no subes</h3><p>Dos o tres semanas con la misma media: añade unas 150 kcal, de los hidratos.</p></div>
    <div><h3>Semanas 6 y 12</h3><p>En la descarga come igual, sin recortar: es cuando te recuperas.</p></div>
  </div>
  <p class="aviso">Cifras de <a href="{FUENTE}">Iraki y otros, 2019</a>, una revisión sobre culturistas que quieren ganar
  músculo; los ajustes de 150 kcal son nuestros. Es una guía general para adultos sanos. Si tienes una enfermedad, tomas
  medicación, estás embarazada o has tenido un trastorno de la alimentación, consulta antes con un profesional.</p>
</section>"""

#: Guía de comida por plan; los que no están no tienen.
GUIAS: dict[str, str] = {"if-super-saiyajin": SAIYAJIN}
