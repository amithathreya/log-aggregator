from fastapi import FastAPI
import logging
from contextlib import asynccontextmanager, contextmanager


logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)




@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting up the application...")
    yield
    logger.info("Shutting down the application...")



app = FastAPI(lifespan=lifespan)

@app.get("/health")
def health_check():
    logger.info("Health check endpoint was called")
    return {"status": "ok"}
    ### more to be written at later stages of the project 

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000,reload=True)