import pickle
from typing import cast

from flask import Flask, render_template, request
from pydantic import ValidationError

from . import db
from .evolution_types import Algorithm
from .generate import create_ga
from .genetic_algorithms.genetic_algorithm import GA
from .models import (
    GenerateRequest,
    GenerateResponse,
    SavedSolution,
    SaveRequest,
    SaveResponse,
)
from .store import store

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.post("/generate")
def generate():
    try:
        request_json = GenerateRequest.model_validate_json(request.data)
    except ValidationError as e:
        return {"error": str(e)}, 400

    if request_json.gid is None:
        if request_json.seed is not None:
            saved = db.get(request_json.seed)
            if saved is None:
                return {"error": f"Unknown solution id: {request_json.seed}"}, 404
            population, selected = saved
            ga = cast(GA, pickle.loads(population))
            ga.evolve([selected])
        else:
            ga = create_ga(request_json.algorithm)
        gid = store.add(ga)
    else:
        gid = request_json.gid
        ga = store.get(gid)
        if ga is None:
            return {"error": f"Unknown or expired generation id: {gid}"}, 404
        ga.evolve(request_json.pids)

    return GenerateResponse(gid=gid, algorithm=ga.algorithm, grooves=ga.grooves()).model_dump()

@app.post("/solutions")
def save_solution():
    try:
        request_json = SaveRequest.model_validate_json(request.data)
    except ValidationError as e:
        return {"error": str(e)}, 400

    ga = store.get(request_json.gid)
    if ga is None:
        return {"error": f"Unknown or expired generation id: {request_json.gid}"}, 404
    groove = dict(ga.grooves()).get(request_json.id)
    if groove is None:
        return {"error": f"Unknown solution id in generation: {request_json.id}"}, 404

    id = db.save(ga.algorithm, pickle.dumps(ga), request_json.id, groove)
    return SaveResponse(id=id).model_dump()

@app.get("/solutions")
def list_solutions():
    try:
        algorithm = Algorithm(request.args.get("algorithm", ""))
    except ValueError:
        return {"error": "Unknown algorithm"}, 400

    return [SavedSolution(id=id, groove=groove).model_dump() for id, groove in db.list_solutions(algorithm)]

if __name__ == "__main__":
    app.run(debug=True)
