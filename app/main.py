from fastapi import FastAPI


from app.routers.fulltextsearch.router import router as fulltextsearch_router
from app.routers.semanticsearch.router import router as semanticsearch_router
from app.routers.hybridsearch.router import router as hybridsearch_router
from app.routers.chunkedsearch.router import router as chunkedsearch_router

app = FastAPI()



app.include_router(fulltextsearch_router, prefix="/fulltextsearch", tags=["Fulltext Search"])
app.include_router(semanticsearch_router, prefix="/semanticsearch", tags=["Semantic Search"])
app.include_router(hybridsearch_router, prefix="/hybridsearch", tags=["Hybrid Search"])
app.include_router(chunkedsearch_router, prefix="/chunkedsearch", tags=["Chunked Search"])

@app.get("/")
def root():
    return {"message": "Smart Campus Assistant API"}
