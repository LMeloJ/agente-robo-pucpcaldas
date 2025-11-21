package com.robo.chat

import retrofit2.Retrofit
import retrofit2.converter.gson.GsonConverterFactory
import retrofit2.http.Body
import retrofit2.http.POST

// Base URL - change this to your backend server URL
private const val BASE_URL = "http://10.0.2.2:8000/" // Android emulator localhost
// For physical device, use your computer's IP: "http://192.168.1.X:8000/"

data class ChatRequest(
    val prompt: String,
    val sessionId: String = "default"
)

data class ChatResponse(
    val response: String,
    val questionsRemaining: Int
)

interface ChatApi {
    @POST("chat")
    suspend fun chat(@Body request: ChatRequest): ChatResponse
}

object ChatApiService {
    fun create(): ChatApi {
        val retrofit = Retrofit.Builder()
            .baseUrl(BASE_URL)
            .addConverterFactory(GsonConverterFactory.create())
            .build()
        
        return retrofit.create(ChatApi::class.java)
    }
}

