"""
Application Configuration
Loads settings from environment variables using Pydantic
Supports multiple vendors for STT, TTS, and LLM services
"""
from typing import List, Literal, Optional, Union
from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""

    # =================================================================
    # ENVIRONMENT & SERVER
    # =================================================================
    ENVIRONMENT: str = Field(default="development", description="Environment: development, staging, production")
    HOST: str = Field(default="0.0.0.0", description="Server host")
    PORT: int = Field(default=8000, description="Server port")

    # =================================================================
    # ACTIVE PROVIDERS (switch between vendors)
    # =================================================================
    STT_PROVIDER: Literal["deepgram", "assemblyai", "openai", "azure", "google"] = Field(
        default="deepgram", description="Active STT provider"
    )
    TTS_PROVIDER: Literal["azure", "elevenlabs", "openai", "google", "aws"] = Field(
        default="azure", description="Active TTS provider"
    )
    LLM_PROVIDER: Literal["google", "openai", "anthropic", "groq", "mistral", "cohere"] = Field(
        default="google", description="Active LLM provider"
    )

    # =================================================================
    # STT PROVIDERS - Speech-to-Text
    # =================================================================
    # Deepgram (recommended - best price/performance)
    DEEPGRAM_API_KEY: Optional[str] = Field(default=None, description="Deepgram API key")
    DEEPGRAM_MODEL: str = Field(default="nova-3", description="Deepgram model")

    # AssemblyAI
    ASSEMBLYAI_API_KEY: Optional[str] = Field(default=None, description="AssemblyAI API key")
    ASSEMBLYAI_MODEL: str = Field(default="best", description="AssemblyAI model: best, nano")

    # OpenAI Whisper
    OPENAI_API_KEY: Optional[str] = Field(default=None, description="OpenAI API key (for Whisper STT & TTS)")
    OPENAI_STT_MODEL: str = Field(default="whisper-1", description="OpenAI Whisper model")

    # Azure Speech Services (STT)
    AZURE_SPEECH_KEY: Optional[str] = Field(default=None, description="Azure Speech Services key")
    AZURE_SPEECH_REGION: str = Field(default="eastus", description="Azure Speech region")

    # Google Cloud Speech-to-Text
    GOOGLE_CLOUD_PROJECT: Optional[str] = Field(default=None, description="Google Cloud project ID")
    GOOGLE_APPLICATION_CREDENTIALS: Optional[str] = Field(default=None, description="Path to Google service account JSON")

    # =================================================================
    # TTS PROVIDERS - Text-to-Speech
    # =================================================================
    # Azure Neural TTS (recommended - best multilingual)
    AZURE_TTS_DEFAULT_VOICE: str = Field(default="en-GB-SoniaNeural", description="Default Azure TTS voice")

    # ElevenLabs (most natural voices)
    ELEVENLABS_API_KEY: Optional[str] = Field(default=None, description="ElevenLabs API key")
    ELEVENLABS_VOICE_ID: str = Field(default="21m00Tcm4TlvDq8ikWAM", description="ElevenLabs voice ID (Rachel)")
    ELEVENLABS_MODEL: str = Field(default="eleven_multilingual_v2", description="ElevenLabs model")

    # OpenAI TTS
    OPENAI_TTS_MODEL: str = Field(default="tts-1", description="OpenAI TTS model: tts-1, tts-1-hd")
    OPENAI_TTS_VOICE: str = Field(default="nova", description="OpenAI TTS voice: alloy, echo, fable, onyx, nova, shimmer")

    # Google Cloud TTS
    GOOGLE_TTS_VOICE: str = Field(default="en-US-Neural2-C", description="Google Cloud TTS voice")
    GOOGLE_TTS_LANGUAGE: str = Field(default="en-US", description="Google TTS language code")

    # AWS Polly
    AWS_ACCESS_KEY_ID: Optional[str] = Field(default=None, description="AWS access key ID")
    AWS_SECRET_ACCESS_KEY: Optional[str] = Field(default=None, description="AWS secret access key")
    AWS_REGION: str = Field(default="us-east-1", description="AWS region")
    AWS_POLLY_VOICE: str = Field(default="Joanna", description="AWS Polly voice ID")
    AWS_POLLY_ENGINE: str = Field(default="neural", description="AWS Polly engine: standard, neural")

    # =================================================================
    # LLM PROVIDERS - Large Language Models
    # =================================================================
    # Google Gemini (recommended - best for multilingual)
    GOOGLE_AI_API_KEY: Optional[str] = Field(default=None, description="Google AI (Gemini) API key")
    GEMINI_MODEL: str = Field(default="gemini-2.0-flash-exp", description="Gemini model")
    GEMINI_TEMPERATURE: float = Field(default=0.7, description="Gemini temperature")
    GEMINI_MAX_TOKENS: int = Field(default=2048, description="Gemini max tokens")

    # OpenAI GPT
    OPENAI_LLM_MODEL: str = Field(default="gpt-4o", description="OpenAI model: gpt-4o, gpt-4o-mini, gpt-4-turbo")
    OPENAI_TEMPERATURE: float = Field(default=0.7, description="OpenAI temperature")
    OPENAI_MAX_TOKENS: int = Field(default=2048, description="OpenAI max tokens")

    # Anthropic Claude
    ANTHROPIC_API_KEY: Optional[str] = Field(default=None, description="Anthropic API key")
    ANTHROPIC_MODEL: str = Field(default="claude-sonnet-4-20250514", description="Anthropic model")
    ANTHROPIC_TEMPERATURE: float = Field(default=0.7, description="Anthropic temperature")
    ANTHROPIC_MAX_TOKENS: int = Field(default=2048, description="Anthropic max tokens")

    # Groq (fastest inference)
    GROQ_API_KEY: Optional[str] = Field(default=None, description="Groq API key")
    GROQ_MODEL: str = Field(default="llama-3.3-70b-versatile", description="Groq model")
    GROQ_TEMPERATURE: float = Field(default=0.7, description="Groq temperature")
    GROQ_MAX_TOKENS: int = Field(default=2048, description="Groq max tokens")

    # Mistral AI
    MISTRAL_API_KEY: Optional[str] = Field(default=None, description="Mistral API key")
    MISTRAL_MODEL: str = Field(default="mistral-large-latest", description="Mistral model")
    MISTRAL_TEMPERATURE: float = Field(default=0.7, description="Mistral temperature")
    MISTRAL_MAX_TOKENS: int = Field(default=2048, description="Mistral max tokens")

    # Cohere
    COHERE_API_KEY: Optional[str] = Field(default=None, description="Cohere API key")
    COHERE_MODEL: str = Field(default="command-r-plus", description="Cohere model")
    COHERE_TEMPERATURE: float = Field(default=0.7, description="Cohere temperature")
    COHERE_MAX_TOKENS: int = Field(default=2048, description="Cohere max tokens")

    # =================================================================
    # DATABASE - Supabase
    # =================================================================
    SUPABASE_URL: str = Field(..., description="Supabase project URL")
    SUPABASE_SERVICE_ROLE_KEY: str = Field(..., description="Supabase service role key (admin)")
    SUPABASE_ANON_KEY: str = Field(..., description="Supabase anon key (public)")

    # =================================================================
    # AUTHENTICATION - Clerk
    # =================================================================
    CLERK_SECRET_KEY: str = Field(..., description="Clerk secret key for JWT verification")
    CLERK_PUBLISHABLE_KEY: str = Field(..., description="Clerk publishable key")
    CLERK_WEBHOOK_SECRET: str = Field(..., description="Clerk webhook signing secret")

    # =================================================================
    # STORAGE - Cloudflare R2
    # =================================================================
    R2_ACCESS_KEY_ID: str = Field(..., description="Cloudflare R2 access key ID")
    R2_SECRET_ACCESS_KEY: str = Field(..., description="Cloudflare R2 secret access key")
    R2_BUCKET_NAME: str = Field(default="confitalk-audio", description="R2 bucket name")
    R2_ENDPOINT: str = Field(..., description="R2 endpoint URL")
    R2_PUBLIC_URL: Optional[str] = Field(default=None, description="R2 public URL (if using custom domain)")

    # =================================================================
    # CORS
    # =================================================================
    CORS_ORIGINS: Union[List[str], str] = Field(
        default=["http://localhost:3000", "http://localhost:3001"],
        description="Allowed CORS origins (comma-separated string or list)"
    )

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse comma-separated CORS origins string into list"""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",") if origin.strip()]
        return v

    # =================================================================
    # APPLICATION SETTINGS
    # =================================================================
    MAX_AUDIO_SIZE_MB: int = Field(default=10, description="Maximum audio file size in MB")
    SESSION_TIMEOUT_MINUTES: int = Field(default=30, description="Session timeout in minutes")

    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
