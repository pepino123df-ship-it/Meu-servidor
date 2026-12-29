package br.com.mcpscreencapture

import android.app.Activity
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.content.IntentFilter
import android.media.projection.MediaProjectionManager
import android.os.Build
import android.os.Bundle
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView
import androidx.activity.ComponentActivity
import androidx.activity.result.contract.ActivityResultContracts

class MainActivity : ComponentActivity() {
 private lateinit var server: EditText
 private lateinit var token: EditText
 private lateinit var status: TextView
 private lateinit var analysis: TextView

 private val analysisReceiver = object : BroadcastReceiver() {
  override fun onReceive(context: Context?, intent: Intent?) {
   val text = intent?.getStringExtra("text") ?: return
   analysis.text = text
   status.text = "Análise recebida."
  }
 }

 private val permission = registerForActivityResult(ActivityResultContracts.StartActivityForResult()) { result ->
  if (result.resultCode == Activity.RESULT_OK && result.data != null) {
   val service = Intent(this, ScreenCaptureService::class.java).apply {
    action = ScreenCaptureService.START
    putExtra("code", result.resultCode)
    putExtra("data", result.data)
    putExtra("server", server.text.toString().trim())
    putExtra("token", token.text.toString())
   }
   startForegroundService(service)
   status.text = "Transmissão iniciada. Aguardando análise do Gemini..."
  } else status.text = "Compartilhamento cancelado."
 }

 override fun onCreate(savedInstanceState: Bundle?) {
  super.onCreate(savedInstanceState)
  val root = LinearLayout(this).apply { orientation=LinearLayout.VERTICAL; setPadding(30,40,30,20) }
  server = EditText(this).apply { hint="Servidor HTTPS"; setText("https://meu-servidor-4.onrender.com"); setSingleLine(true) }
  token = EditText(this).apply { hint="SCREEN_SHARE_TOKEN"; setSingleLine(true); inputType=129 }
  status = TextView(this).apply { text="A transmissão só começa após sua autorização." }
  analysis = TextView(this).apply { text="As respostas do Gemini aparecerão aqui."; textSize=16f; setPadding(0,20,0,20) }
  val start = Button(this).apply {
   text="Iniciar transmissão"
   setOnClickListener {
    if (!server.text.toString().startsWith("https://") || token.text.isNullOrBlank()) {
     status.text="Informe o servidor HTTPS e o token."
    } else {
     val mgr=getSystemService(MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
     permission.launch(mgr.createScreenCaptureIntent())
    }
   }
  }
  val stop = Button(this).apply {
   text="Parar transmissão"
   setOnClickListener {
    startService(Intent(this@MainActivity,ScreenCaptureService::class.java).setAction(ScreenCaptureService.STOP))
    status.text="Transmissão parada."
   }
  }
  root.addView(TextView(this).apply { text="MCP — Compartilhamento de tela"; textSize=20f })
  root.addView(server); root.addView(token); root.addView(start); root.addView(stop); root.addView(status)
  root.addView(TextView(this).apply { text="Resposta do Gemini"; textSize=18f; setPadding(0,24,0,8) })
  val scroll = ScrollView(this).apply { addView(analysis) }
  root.addView(scroll, LinearLayout.LayoutParams(-1, 0, 1f))
  setContentView(root)

  val filter = IntentFilter(ScreenCaptureService.ACTION_ANALYSIS)
  if (Build.VERSION.SDK_INT >= 33) registerReceiver(analysisReceiver, filter, Context.RECEIVER_NOT_EXPORTED)
  else @Suppress("DEPRECATION") registerReceiver(analysisReceiver, filter)
 }

 override fun onDestroy() {
  try { unregisterReceiver(analysisReceiver) } catch (_: Exception) {}
  super.onDestroy()
 }
}
