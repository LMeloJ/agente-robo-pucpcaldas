package com.robo.chat

import android.Manifest
import android.content.Intent
import android.media.MediaPlayer
import android.os.Bundle
import android.speech.RecognizerIntent
import android.speech.tts.TextToSpeech
import android.util.Log
import android.widget.Toast
import androidx.activity.result.contract.ActivityResultContracts
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.lifecycleScope
import com.robo.chat.databinding.ActivityMainBinding
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import java.util.Locale

class MainActivity : AppCompatActivity(), TextToSpeech.OnInitListener {
    
    private lateinit var binding: ActivityMainBinding
    private lateinit var textToSpeech: TextToSpeech
    private lateinit var apiService: ChatApi
    private var isRecording = false
    private var isProcessing = false
    
    // Waiting audio texts (em português)
    private val waitingPhrases = listOf(
        "Deixe-me pensar nisso",
        "Essa é uma boa pergunta",
        "Deixe-me ver...",
        "Que pergunta interessante!",
        "Preciso pensar um pouco sobre isso"
    )
    
    // Locale para português brasileiro
    private val portugueseLocale = Locale("pt", "BR")
    private var currentWaitingPhraseIndex = 0
    private var waitingMediaPlayer: MediaPlayer? = null
    private var isPlayingWaitingAudio = false
    
    // Genie wishes (3 questions context)
    private var questionsRemaining = 3
    
    private val requestPermissionLauncher = registerForActivityResult(
        ActivityResultContracts.RequestPermission()
    ) { isGranted: Boolean ->
        if (isGranted) {
            startRecording()
        } else {
            Toast.makeText(this, "Permissão de microfone é necessária", Toast.LENGTH_SHORT).show()
        }
    }
    
    private val speechRecognitionLauncher = registerForActivityResult(
        ActivityResultContracts.StartActivityForResult()
    ) { result ->
        if (result.resultCode == RESULT_OK) {
            val spokenText = result.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)
                ?.get(0) ?: ""
            if (spokenText.isNotEmpty()) {
                processUserInput(spokenText)
            }
        }
        isRecording = false
        updateUI()
    }
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        binding = ActivityMainBinding.inflate(layoutInflater)
        setContentView(binding.root)
        
        // Initialize Text-to-Speech
        textToSpeech = TextToSpeech(this, this)
        
        // Initialize API service
        apiService = ChatApiService.create()
        
        // Setup button click listener
        binding.recordButton.setOnClickListener {
            if (!isRecording && !isProcessing) {
                requestMicrophonePermission()
            } else if (isRecording) {
                stopRecording()
            }
        }
        
        // Initialize genie wishes display
        questionsRemaining = 3  // Garantir que começa com 3
        Log.d("GenieWishes", "Initializing with questionsRemaining: $questionsRemaining")
        updateGenieWishes()
    }
    
    private fun requestMicrophonePermission() {
        when {
            android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.M -> {
                if (checkSelfPermission(Manifest.permission.RECORD_AUDIO) ==
                    android.content.pm.PackageManager.PERMISSION_GRANTED
                ) {
                    startRecording()
                } else {
                    requestPermissionLauncher.launch(Manifest.permission.RECORD_AUDIO)
                }
            }
            else -> {
                startRecording()
            }
        }
    }
    
    private fun startRecording() {
        isRecording = true
        updateUI()
        
        val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).apply {
            putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            putExtra(RecognizerIntent.EXTRA_LANGUAGE, "pt-BR") // Português brasileiro
            putExtra(RecognizerIntent.EXTRA_PROMPT, "Fale sua pergunta...")
        }
        
        speechRecognitionLauncher.launch(intent)
    }
    
    private fun stopRecording() {
        isRecording = false
        updateUI()
        // Speech recognition will stop automatically when activity finishes
    }
    
    private fun processUserInput(userInput: String) {
        if (userInput.isBlank()) return
        
        isProcessing = true
        updateUI()
        
        // Show user input
        binding.userInputText.text = "Você: $userInput"
        binding.robotResponseText.text = "Robô está pensando..."
        
        // Start playing waiting phrases in a loop
        startWaitingAudioLoop()
        
        // Call API
        lifecycleScope.launch {
            try {
                val response = apiService.chat(ChatRequest(prompt = userInput))
                
                // Stop waiting audio
                stopWaitingAudio()
                
                // Update genie wishes
                // Se receber 0, significa que completou 3 perguntas, então resetar para 3
                val receivedValue = response.questionsRemaining
                questionsRemaining = if (receivedValue == 0) {
                    3  // Novo conjunto de 3 perguntas
                } else {
                    receivedValue
                }
                Log.d("GenieWishes", "Received: $receivedValue, Updated to: $questionsRemaining")
                updateGenieWishes()
                
                // Display response
                binding.robotResponseText.text = "Robô: ${response.response}"
                
                // Convert response to speech
                speakText(response.response)
                
            } catch (e: Exception) {
                stopWaitingAudio()
                binding.robotResponseText.text = "Erro: ${e.message}"
                Toast.makeText(this@MainActivity, "Erro: ${e.message}", Toast.LENGTH_LONG).show()
            } finally {
                isProcessing = false
                updateUI()
            }
        }
    }
    
    private fun startWaitingAudioLoop() {
        isPlayingWaitingAudio = true
        lifecycleScope.launch {
            while (isPlayingWaitingAudio && isProcessing) {
                if (waitingPhrases.isNotEmpty()) {
                    val phrase = waitingPhrases[currentWaitingPhraseIndex]
                    speakText(phrase)
                    currentWaitingPhraseIndex = (currentWaitingPhraseIndex + 1) % waitingPhrases.size
                    
                    // Wait for TTS to finish (approximately 3 seconds per phrase)
                    delay(3000)
                } else {
                    break
                }
            }
        }
    }
    
    private fun stopWaitingAudio() {
        isPlayingWaitingAudio = false
        // TTS will stop when new text is spoken
        textToSpeech.stop()
    }
    
    private fun speakText(text: String) {
        if (::textToSpeech.isInitialized) {
            textToSpeech.speak(text, TextToSpeech.QUEUE_FLUSH, null, null)
        }
    }
    
    private fun updateUI() {
        binding.recordButton.isEnabled = !isProcessing
        binding.recordButton.text = when {
            isRecording -> "Parar Gravação"
            isProcessing -> "Processando..."
            else -> "Iniciar Gravação"
        }
    }
    
    private fun updateGenieWishes() {
        Log.d("GenieWishes", "Updating UI with questionsRemaining: $questionsRemaining")
        
        binding.genieWishesText.text = "Perguntas restantes: $questionsRemaining"
        
        // Update visual representation (you can enhance this with images/icons)
        val wishesText = when (questionsRemaining) {
            3 -> "✨✨✨"
            2 -> "✨✨"
            1 -> "✨"
            0 -> "✨✨✨"  // Se chegar a 0, mostrar 3 (novo conjunto)
            else -> "✨✨✨"  // Fallback
        }
        binding.genieWishesVisual.text = wishesText
    }
    
    override fun onInit(status: Int) {
        if (status == TextToSpeech.SUCCESS) {
            // Configurar TTS para português brasileiro
            val result = textToSpeech.setLanguage(portugueseLocale)
            if (result == TextToSpeech.LANG_MISSING_DATA || result == TextToSpeech.LANG_NOT_SUPPORTED) {
                Toast.makeText(this, "Idioma português não suportado", Toast.LENGTH_SHORT).show()
            }
        } else {
            Toast.makeText(this, "Falha na inicialização do Text-to-Speech", Toast.LENGTH_SHORT).show()
        }
    }
    
    override fun onDestroy() {
        super.onDestroy()
        if (::textToSpeech.isInitialized) {
            textToSpeech.stop()
            textToSpeech.shutdown()
        }
        waitingMediaPlayer?.release()
    }
}
