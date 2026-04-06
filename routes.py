from flask import Blueprint, jsonify, request
from storage import get_redis
from episodes import EPISODES

api = Blueprint("api", __name__)
r = get_redis()

#Listar capítulos
@api.route("/episodes", methods=["GET"])
def list_episodes():
    response = []

    for ep in EPISODES:
        status = "disponible"

        if r.exists(f"rent:{ep['id']}"):
            status = "alquilado"
        elif r.exists(f"hold:{ep['id']}"):
            status = "reservado"

        response.append({
            "id": ep["id"],
            "season": ep["season"],
            "episode": ep["episode"],
            "title": ep["title"],
            "status": status
        })

    return jsonify(response)

#Reservar (4 min)
@api.route("/reserve/<int:ep_id>", methods=["POST"])
def reserve(ep_id):
    if r.exists(f"rent:{ep_id}"):
        return jsonify({"error": "Ya está alquilado"})

    r.setex(f"hold:{ep_id}", 240, "1")

    return jsonify({"msg": "Reservado por 4 minutos"})

#Confirmar pago (24 hs)
@api.route("/pay", methods=["POST"])
def pay():
    data = request.json
    ep_id = data.get("id")
    price = data.get("price")

    if not r.exists(f"hold:{ep_id}"):
        return jsonify({"error": "Reserva expirada"})

    r.delete(f"hold:{ep_id}")
    r.setex(f"rent:{ep_id}", 86400, price)

    return jsonify({"msg": "Alquilado por 24 hs"})