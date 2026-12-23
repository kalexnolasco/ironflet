package {{ cookiecutter.org_name_2 }}.{{ cookiecutter.package_name }}

import android.app.Activity
import android.content.Intent
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Matrix
import android.media.ExifInterface
import android.net.Uri
import android.os.Bundle
import android.provider.MediaStore
import androidx.core.content.FileProvider
import java.io.ByteArrayInputStream
import java.io.File
import kotlin.concurrent.thread

/** Con nombre propio para no chocar con el `FileProvider` que declare otro plugin. */
class FotoProvider : FileProvider()

/**
 * La foto de «¿Qué máquina es?» (`foto_maquina.py`).
 *
 * Flet no abre la cámara ni deja a Python hablar con Kotlin. Sí abre direcciones, así que Python lanza
 * `ironflet-foto://camara` (o `galeria`), Android trae esta pantalla transparente y el resultado queda en la caché:
 * `foto_maquina.jpg`, derecha y de 1024 px como mucho, o `foto_maquina.no` con «cancelada» o «error».
 *
 * No necesita el permiso de cámara: la foto la hace la app de cámara del móvil. Está exportada porque Android 14 no
 * entrega una dirección a una pantalla privada; lo único que puede pedirle otra app es que la persona haga una foto,
 * y nada de fuera elige dónde se escribe.
 */
class FotoActivity : Activity() {
    private val original by lazy { File(File(cacheDir, "foto").apply { mkdirs() }, "camara.jpg") }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        // Recreada con la cámara delante (giro, poca memoria): el resultado llegará igual.
        if (savedInstanceState != null) return
        try {
            if (intent?.data?.host == "galeria") {
                val pedir = Intent(Intent.ACTION_GET_CONTENT)
                    .addCategory(Intent.CATEGORY_OPENABLE)
                    .setType("image/*")
                startActivityForResult(pedir, GALERIA)
            } else {
                original.delete()
                val destino = FileProvider.getUriForFile(this, "$packageName.fotos", original)
                val pedir = Intent(MediaStore.ACTION_IMAGE_CAPTURE)
                    .putExtra(MediaStore.EXTRA_OUTPUT, destino)
                    .addFlags(Intent.FLAG_GRANT_WRITE_URI_PERMISSION or Intent.FLAG_GRANT_READ_URI_PERMISSION)
                startActivityForResult(pedir, CAMARA)
            }
        } catch (e: Exception) {
            terminar("error")
        }
    }

    @Deprecated("Activity a secas: la API nueva pide androidx.activity")
    override fun onActivityResult(requestCode: Int, resultCode: Int, data: Intent?) {
        super.onActivityResult(requestCode, resultCode, data)
        val elegida: Uri? = data?.data
        if (resultCode != RESULT_OK || (requestCode == GALERIA && elegida == null)) {
            original.delete()
            terminar("cancelada")
            return
        }
        thread {
            val bien = try {
                val bytes = if (requestCode == GALERIA) {
                    contentResolver.openInputStream(elegida!!)!!.use { it.readBytes() }
                } else {
                    original.readBytes()
                }
                encoger(bytes)
                true
            } catch (e: Throwable) { // también OutOfMemoryError con una foto enorme
                false
            }
            original.delete()
            runOnUiThread { terminar(if (bien) null else "error") }
        }
    }

    /** Derecha, de 1024 px como mucho y sin metadatos (la foto original lleva el lugar donde se hizo). */
    private fun encoger(bytes: ByteArray) {
        val medir = BitmapFactory.Options().apply { inJustDecodeBounds = true }
        BitmapFactory.decodeByteArray(bytes, 0, bytes.size, medir)
        val lado = maxOf(medir.outWidth, medir.outHeight)
        require(lado > 0) { "no es una imagen" }
        var salto = 1
        while (lado / (salto * 2) >= LADO) salto *= 2
        val leer = BitmapFactory.Options().apply { inSampleSize = salto }
        val foto = BitmapFactory.decodeByteArray(bytes, 0, bytes.size, leer)!!

        val giro = when (
            ExifInterface(ByteArrayInputStream(bytes))
                .getAttributeInt(ExifInterface.TAG_ORIENTATION, ExifInterface.ORIENTATION_NORMAL)
        ) {
            ExifInterface.ORIENTATION_ROTATE_90 -> 90f
            ExifInterface.ORIENTATION_ROTATE_180 -> 180f
            ExifInterface.ORIENTATION_ROTATE_270 -> 270f
            else -> 0f
        }
        val escala = minOf(1f, LADO.toFloat() / maxOf(foto.width, foto.height))
        val m = Matrix().apply { postScale(escala, escala); postRotate(giro) }
        val lista = Bitmap.createBitmap(foto, 0, 0, foto.width, foto.height, m, true)

        // Se escribe aparte y se renombra: Python mira si existe, y no puede leerla a medias.
        val medias = File(cacheDir, "foto_maquina.tmp")
        medias.outputStream().use { lista.compress(Bitmap.CompressFormat.JPEG, 82, it) }
        check(medias.renameTo(File(cacheDir, "foto_maquina.jpg")))
    }

    private fun terminar(motivo: String?) {
        if (motivo != null) {
            try {
                val medias = File(cacheDir, "foto_maquina.tmp")
                medias.writeText(motivo)
                medias.renameTo(File(cacheDir, "foto_maquina.no"))
            } catch (e: Exception) {
                // Sin sitio en la caché: la pantalla de la app deja cancelar la espera.
            }
        }
        finish()
    }

    companion object {
        private const val CAMARA = 1
        private const val GALERIA = 2
        private const val LADO = 1024
    }
}
