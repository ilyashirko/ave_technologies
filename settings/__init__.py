from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict
from pydantic_settings import BaseSettings
from pydantic import Field, ConfigDict
from fastapi import FastAPI
from redis import asyncio as aRedisModel
from contextlib import asynccontextmanager
from dotenv import load_dotenv

load_dotenv()

class Envs(BaseSettings):
    APP_HOST: str = Field(default="0.0.0.0")
    APP_PORT: int = Field(default=5000)

    APP_LOG_LEVEL: str = Field(default="info")

    REDIS_HOST: str = Field(default="localhost")
    REDIS_PORT: int = Field(default=6379)
    REDIS_DB: int = Field(default=0)

    model_config = ConfigDict(env_prefix="")

    @property
    def redis_url(self) -> str:
        return f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/{self.REDIS_DB}"

env = Envs()

@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = await aRedisModel.from_url(
        env.redis_url,
        decode_responses=True
    )
    await app.state.redis.ping()
    yield
    await app.state.redis.aclose()

app = FastAPI(title="Phone-Address Service", version="0.1.0", lifespan=lifespan)
