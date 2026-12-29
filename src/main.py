from fastapi import FastAPI


app = FastAPI()


@app.get("/")
def read_root() -> dict[str, str]:
    return {"message": "hello world!", "color": "green"}


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
