package br.com.mcpscreencapture

import android.app.*
import android.content.Intent
import android.content.pm.ServiceInfo
import android.graphics.Bitmap
import android.hardware.display.DisplayManager
import android.hardware.display.VirtualDisplay
import android.media.ImageReader
import android.media.projection.MediaProjection
import android.media.projection.MediaProjectionManager
import android.os.*
import android.util.Base64
import okhttp3.*
import org.json.JSONObject
import java.io.ByteArrayOutputStream
import java.util.concurrent.TimeUnit

class ScreenCaptureService : Service() {
 companion object {
  const val START="mcp.screen.START"
  const val STOP="mcp.screen.STOP"
  const val ACTION_ANALYSIS="br.com.mcpscreencapture.ANALYSIS"
  private const val CHANNEL="mcp_screen"
 }
 private var projection:MediaProjection?=null
 private var reader:ImageReader?=null
 private var display:VirtualDisplay?=null
 private var socket:WebSocket?=null
 private var client:OkHttpClient?=null
 private var thread:HandlerThread?=null
 private var handler:Handler?=null
 private var lastFrame=0L

 override fun onStartCommand(intent:Intent?,flags:Int,startId:Int):Int {
  if(intent?.action==STOP){ stopCapture(); stopSelf(); return START_NOT_STICKY }
  if(intent?.action==START) startCapture(intent)
  return START_NOT_STICKY
 }

 private fun startCapture(intent:Intent) {
  val channel=NotificationChannel(CHANNEL,"Compartilhamento de tela",NotificationManager.IMPORTANCE_LOW)
  getSystemService(NotificationManager::class.java).createNotificationChannel(channel)
  val note=Notification.Builder(this,CHANNEL).setContentTitle("Transmissão de tela ativa")
   .setContentText("A tela está sendo compartilhada. Use Parar para encerrar.")
   .setSmallIcon(android.R.drawable.presence_video_online).setOngoing(true).build()
  if(Build.VERSION.SDK_INT>=29) startForeground(5,note,ServiceInfo.FOREGROUND_SERVICE_TYPE_MEDIA_PROJECTION)
  else startForeground(5,note)

  @Suppress("DEPRECATION")
  val data=if(Build.VERSION.SDK_INT>=33) intent.getParcelableExtra("data",Intent::class.java) else intent.getParcelableExtra("data")
  if(data==null){stopSelf();return}
  val mgr=getSystemService(MEDIA_PROJECTION_SERVICE) as MediaProjectionManager
  projection=mgr.getMediaProjection(intent.getIntExtra("code",0),data)
  val dm=resources.displayMetrics
  val width=dm.widthPixels.coerceAtMost(960)
  val height=(dm.heightPixels*width/dm.widthPixels).coerceAtLeast(1)
  thread=HandlerThread("mcp-screen").also{it.start()}
  handler=Handler(thread!!.looper)
  reader=ImageReader.newInstance(width,height,android.graphics.PixelFormat.RGBA_8888,2)
  projection?.registerCallback(object:MediaProjection.Callback(){override fun onStop(){stopCapture();stopSelf()}},handler)
  display=projection?.createVirtualDisplay("MCP screen",width,height,dm.densityDpi,DisplayManager.VIRTUAL_DISPLAY_FLAG_AUTO_MIRROR,reader?.surface,null,handler)

  val base=intent.getStringExtra("server").orEmpty().removeSuffix("/")
  val url=base.replaceFirst("https://","wss://")+"/screen/stream"
  client=OkHttpClient.Builder().readTimeout(0,TimeUnit.MILLISECONDS).build()
  val req=Request.Builder().url(url).header("Authorization","Bearer "+intent.getStringExtra("token").orEmpty()).build()
  socket=client!!.newWebSocket(req,object:WebSocketListener(){
   override fun onOpen(webSocket:WebSocket,response:Response){
    broadcastStatus("Conectado ao servidor. Analisando a tela...")
   }
   override fun onMessage(webSocket:WebSocket,text:String){
    try{
     val message=JSONObject(text)
     when(message.optString("type")){
      "analysis"->{
       val result=message.optJSONObject("result")
       val answer=result?.optString("analise").orEmpty()
       if(answer.isNotBlank()) sendBroadcast(Intent(ACTION_ANALYSIS).setPackage(packageName).putExtra("text",answer))
      }
      "error"->broadcastStatus(message.optString("message","Erro ao enviar quadro."))
     }
    }catch(_:Exception){}
   }
   override fun onFailure(webSocket:WebSocket,t:Throwable,response:Response?){
    broadcastStatus("Falha na conexão com o servidor: "+(t.message ?: "erro desconhecido"))
   }
   override fun onClosed(webSocket:WebSocket,code:Int,reason:String){
    broadcastStatus("Conexão encerrada.")
   }
  })

  reader?.setOnImageAvailableListener({src->
   val now=SystemClock.elapsedRealtime()
   if(now-lastFrame<700L){src.acquireLatestImage()?.close();return@setOnImageAvailableListener}
   val img=src.acquireLatestImage()?:return@setOnImageAvailableListener
   try{
    val plane=img.planes[0]; val stride=plane.pixelStride
    val padded=width+(plane.rowStride-stride*width)/stride
    val bmp=Bitmap.createBitmap(padded,height,Bitmap.Config.ARGB_8888)
    bmp.copyPixelsFromBuffer(plane.buffer)
    val crop=Bitmap.createBitmap(bmp,0,0,width,height)
    val bytes=ByteArrayOutputStream().use{out->crop.compress(Bitmap.CompressFormat.JPEG,50,out);out.toByteArray()}
    bmp.recycle();crop.recycle()
    val msg=JSONObject().put("type","frame").put("mime_type","image/jpeg")
     .put("data",Base64.encodeToString(bytes,Base64.NO_WRAP)).toString()
    socket?.send(msg);lastFrame=now
   }catch(_:Exception){}finally{img.close()}
  },handler)
 }

 private fun broadcastStatus(text:String){
  sendBroadcast(Intent(ACTION_ANALYSIS).setPackage(packageName).putExtra("text",text))
 }

 private fun stopCapture(){
  reader?.setOnImageAvailableListener(null,null)
  display?.release();reader?.close();projection?.stop()
  socket?.close(1000,"Parado pelo usuário")
  client?.dispatcher?.executorService?.shutdown()
  thread?.quitSafely()
  display=null;reader=null;projection=null;socket=null;client=null;thread=null;handler=null
  stopForeground(STOP_FOREGROUND_REMOVE)
 }
 override fun onBind(intent:Intent?):IBinder?=null
 override fun onDestroy(){stopCapture();super.onDestroy()}
}
