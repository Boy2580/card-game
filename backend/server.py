import http.server
import socketserver
import threading
import json
import random
import string
import os
import hashlib
import base64
import struct

HOST = os.environ.get("HOST", "0.0.0.0")
PORT = int(os.environ.get("PORT", "8080"))
HTML_FILE = os.environ.get("HTML_FILE", "spire-quiz-duel.html")

GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

QUIZ_BANK = [
    {
        "id": "q1",
        "prompt": "คำถาม: เลือกการ์ดที่ควรลงถังขยะ / กำจัดอย่างถูกต้อง (เลือก 2 ใบ)",
        "pick": 2,
        "cards": [
            {"id": "c1", "name": "ซองบุหรี่ไฟฟ้า", "tag": "ขยะอันตราย", "art": "🧪", "ok": True},
            {"id": "c2", "name": "เข็มฉีดยาใช้แล้ว", "tag": "ติดเชื้อ", "art": "💉", "ok": True},
            {"id": "c3", "name": "น้ำดื่มสะอาด", "tag": "เครื่องดื่ม", "art": "💧", "ok": False},
            {"id": "c4", "name": "สมุดจดเลกเชอร์", "tag": "การเรียน", "art": "📘", "ok": False},
            {"id": "c5", "name": "แอปเปิลสด", "tag": "ผลไม้", "art": "🍎", "ok": False},
            {"id": "c6", "name": "ถุงมือยาง", "tag": "อุปกรณ์", "art": "🧤", "ok": False},
        ],
        "explain": "ซองบุหรี่ไฟฟ้าและเข็มฉีดยาใช้แล้วเป็นสิ่งปนเปื้อน/อันตราย ต้องแยกทิ้งอย่างปลอดภัย"
    },
    {
        "id": "q2",
        "prompt": "คำถาม: สารใดจัดเป็นสารเสพติดหรือมีฤทธิ์กด/กระตุ้นประสาท? (เลือก 2 ใบ)",
        "pick": 2,
        "cards": [
            {"id": "c1", "name": "เฮโรอีน", "tag": "กดประสาท", "art": "⚠️", "ok": True},
            {"id": "c2", "name": "ยาบ้า", "tag": "กระตุ้น", "art": "⚡", "ok": True},
            {"id": "c3", "name": "วิตามินซี", "tag": "อาหารเสริม", "art": "🍊", "ok": False},
            {"id": "c4", "name": "นมสด", "tag": "โภชนาการ", "art": "🥛", "ok": False},
            {"id": "c5", "name": "ชาเขียวไม่หวาน", "tag": "สมุนไพร", "art": "🍵", "ok": False},
            {"id": "c6", "name": "เกลือแร่ ORS", "tag": "การแพทย์", "art": "🩺", "ok": False},
        ],
        "explain": "เฮโรอีนกดประสาทส่วนกลาง และยาบ้ากระตุ้นประสาทอย่างรุนแรง"
    },
    {
        "id": "q3",
        "prompt": "คำถาม: วิธีรับมือความอยากสารเสพติดอย่างปลอดภัย (เลือก 2 ใบ)",
        "pick": 2,
        "cards": [
            {"id": "c1", "name": "โทรสายด่วน 1165", "tag": "ช่วยเหลือ", "art": "📞", "ok": True},
            {"id": "c2", "name": "หายใจ 4-4-4", "tag": "สติ", "art": "🌬️", "ok": True},
            {"id": "c3", "name": "ลองเสพเพิ่ม", "tag": "อันตราย", "art": "🚫", "ok": False},
            {"id": "c4", "name": "รับฝากของแปลก", "tag": "เสี่ยง", "art": "📦", "ok": False},
            {"id": "c5", "name": "ดื่มเหล้ากลบ", "tag": "ซ้ำเติม", "ok": False},
            {"id": "c6", "name": "อดนอนหนัก", "tag": "ทรุด", "art": "😵", "ok": False},
        ],
        "explain": "การขอคำปรึกษา (1165) และการฝึกหายใจมีสติช่วยลดแรงกระตุ้นได้จริง"
    },
    {
        "id": "q4",
        "prompt": "คำถาม: ผลกระทบจากการใช้สารระเหย / ทินเนอร์ (เลือก 1 ใบ)",
        "pick": 1,
        "cards": [
            {"id": "c1", "name": "สมองและตับพัง", "tag": "พิษร้าย", "art": "🧠", "ok": True},
            {"id": "c2", "name": "ปอดแข็งแรงขึ้น", "tag": "เข้าใจผิด", "art": "🫁", "ok": False},
            {"id": "c3", "name": "สายตาคมขึ้น", "tag": "เข้าใจผิด", "art": "👁️", "ok": False},
            {"id": "c4", "name": "ฟันขาวถาวร", "tag": "เข้าใจผิด", "art": "🦷", "ok": False},
            {"id": "c5", "name": "เพิ่มส่วนสูง", "tag": "เข้าใจผิด", "art": "📏", "ok": False},
        ],
        "explain": "สารระเหยทำลายเนื้อเยื่อสมอง ตับ และไตอย่างรุนแรง"
    },
    {
        "id": "q5",
        "prompt": "คำถาม: ข้อใดเป็นอันตรายของบุหรี่ไฟฟ้า? (เลือก 2 ใบ)",
        "pick": 2,
        "cards": [
            {"id": "c1", "name": "นิโคตินเสพติด", "tag": "สมอง", "art": "🔋", "ok": True},
            {"id": "c2", "name": "โลหะหนักในไอ", "tag": "ปอด", "art": "☠️", "ok": True},
            {"id": "c3", "name": "ไอน้ำบริสุทธิ์", "tag": "เท็จ", "art": "☁️", "ok": False},
            {"id": "c4", "name": "แก้ไอได้ทันที", "tag": "เท็จ", "art": "💊", "ok": False},
            {"id": "c5", "name": "เพิ่ม IQ ถาวร", "tag": "เท็จ", "art": "🎓", "ok": False},
            {"id": "c6", "name": "ไร้สารก่อมะเร็ง", "tag": "เท็จ", "art": "🛡️", "ok": False},
        ],
        "explain": "บุหรี่ไฟฟ้ามีนิโคตินสูงและละอองสารพิษที่ทำลายปอดและสมอง"
    }
]

ROOMS = {}
LOCK = threading.Lock()

def make_code():
    return "SP" + "".join(random.choices(string.digits, k=4))

def build_round_deck(q_idx):
    base = QUIZ_BANK[q_idx % len(QUIZ_BANK)]
    cards = [dict(c) for c in base["cards"]]
    random.shuffle(cards)
    return {
        "qIndex": q_idx,
        "prompt": base["prompt"],
        "pick": base["pick"],
        "explain": base["explain"],
        "cards": cards
    }

def ws_send(conn, obj):
    payload = json.dumps(obj, ensure_ascii=False).encode("utf-8")
    header = bytearray()
    header.append(0x81)
    length = len(payload)
    if length < 126:
        header.append(length)
    elif length < 65536:
        header.append(126)
        header.extend(struct.pack("!H", length))
    else:
        header.append(127)
        header.extend(struct.pack("!Q", length))
    conn.sendall(bytes(header) + payload)

def ws_recv(conn):
    first = conn.recv(2)
    if len(first) < 2:
        return None
    opcode = first[0] & 0x0F
    if opcode == 0x8:
        return None
    masked = (first[1] & 0x80) != 0
    length = first[1] & 0x7F
    if length == 126:
        length = struct.unpack("!H", conn.recv(2))[0]
    elif length == 127:
        length = struct.unpack("!Q", conn.recv(8))[0]
    mask = conn.recv(4) if masked else b""
    data = bytearray()
    while len(data) < length:
        chunk = conn.recv(length - len(data))
        if not chunk:
            return None
        data.extend(chunk)
    if masked:
        for i in range(length):
            data[i] ^= mask[i % 4]
    return data.decode("utf-8", errors="ignore")

def handle_ws(conn, addr):
    client = {"conn": conn, "name": "PLAYER", "room": None, "hp": 5.0, "score": 0, "volt": 0}
    try:
        while True:
            raw = ws_recv(conn)
            if raw is None:
                break
            try:
                msg = json.loads(raw)
            except Exception:
                continue
            mtype = msg.get("type")

            if mtype == "hello":
                client["name"] = str(msg.get("name") or "PLAYER").strip().upper()[:14]

            elif mtype == "create_room":
                code = str(msg.get("code") or make_code()).upper()[:10]
                with LOCK:
                    deck = build_round_deck(0)
                    ROOMS[code] = {
                        "code": code,
                        "players": [client],
                        "round": 0,
                        "deck": deck,
                        "target": 10
                    }
                    client["room"] = code
                    client["hp"] = 5.0
                    client["score"] = 0
                    client["volt"] = 0
                ws_send(conn, {"type": "room_created", "code": code, "deck": deck})

            elif mtype == "join_room":
                code = str(msg.get("code") or "").upper()[:10]
                with LOCK:
                    room = ROOMS.get(code)
                    if not room:
                        ws_send(conn, {"type": "room_error", "message": "ไม่พบห้องนี้"})
                        continue
                    if len(room["players"]) >= 2:
                        ws_send(conn, {"type": "room_error", "message": "ห้องเต็มแล้ว"})
                        continue
                    client["room"] = code
                    client["hp"] = 5.0
                    client["score"] = 0
                    client["volt"] = 0
                    room["players"].append(client)
                    p1, p2 = room["players"][0], room["players"][1]
                    deck = room["deck"]
                ws_send(p1["conn"], {"type": "matched", "code": code, "opponent": {"name": p2["name"]}, "deck": deck})
                ws_send(p2["conn"], {"type": "matched", "code": code, "opponent": {"name": p1["name"]}, "deck": deck})

            elif mtype == "relay":
                with LOCK:
                    room = ROOMS.get(client["room"])
                    for p in (room["players"] if room else []):
                        if p is not client:
                            ws_send(p["conn"], msg)

            elif mtype == "end_turn":
                code = client["room"]
                picked_ids = list(msg.get("pickedIds") or [])
                with LOCK:
                    room = ROOMS.get(code)
                    if not room:
                        continue
                    deck = room["deck"]
                    card_map = {c["id"]: c for c in deck["cards"]}
                    picked_cards = [card_map[i] for i in picked_ids if i in card_map]
                    wrong_count = sum(1 for c in picked_cards if not c["ok"])
                    correct_count = sum(1 for c in picked_cards if c["ok"])
                    is_exact = (wrong_count == 0 and correct_count > 0)
                    if is_exact:
                        client["score"] += correct_count
                        client["volt"] += correct_count
                        client["hp"] = min(5.0, round(client["hp"] + 0.5, 1))
                        delta_hp = 0.0
                    else:
                        client["score"] = max(0, client["score"] - 1)
                        client["hp"] = max(0.0, round(client["hp"] - 1.0, 1))
                        delta_hp = -1.0

                    next_round = room["round"] + 1
                    room["round"] = next_round
                    next_deck = build_round_deck(next_round)
                    room["deck"] = next_deck

                    result_payload = {
                        "type": "turn_result",
                        "ok": is_exact,
                        "explain": deck["explain"],
                        "hp": client["hp"],
                        "score": client["score"],
                        "volt": client["volt"],
                        "deltaHp": delta_hp,
                        "nextDeck": next_deck
                    }
                    ws_send(conn, result_payload)

                    for p in room["players"]:
                        if p is not client:
                            ws_send(p["conn"], {
                                "type": "opponent_state",
                                "name": client["name"],
                                "hp": client["hp"],
                                "score": client["score"],
                                "volt": client["volt"],
                                "ok": is_exact
                            })

                    if client["score"] >= room["target"] or client["hp"] <= 0:
                        winner = client["name"] if client["score"] >= room["target"] else "RIVAL"
                        for p in room["players"]:
                            ws_send(p["conn"], {"type": "match_end", "winner": winner})
    finally:
        code = client.get("room")
        if code:
            with LOCK:
                room = ROOMS.get(code)
                if room and client in room["players"]:
                    room["players"].remove(client)
                    for p in room["players"]:
                        try:
                            ws_send(p["conn"], {"type": "opp_left"})
                        except OSError:
                            pass
        try:
            conn.close()
        except Exception:
            pass

class Handler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        upgrade = self.headers.get("Upgrade", "").lower()
        key = self.headers.get("Sec-WebSocket-Key")
        if upgrade == "websocket" and key:
            accept = base64.b64encode(
                hashlib.sha1((key + GUID).encode("utf-8")).digest()
            ).decode("utf-8")
            self.send_response(101, "Switching Protocols")
            self.send_header("Upgrade", "websocket")
            self.send_header("Connection", "Upgrade")
            self.send_header("Sec-WebSocket-Accept", accept)
            self.end_headers()
            handle_ws(self.connection, self.client_address)
            return
        if self.path in ("/", "/index.html"):
            self.path = "/" + HTML_FILE
        return super().do_GET()

    def log_message(self, fmt, *args):
        pass

class ThreadedHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True

if __name__ == "__main__":
    srv = ThreadedHTTPServer((HOST, PORT), Handler)
    print(f"Spire Quiz Duel Server running at http://{HOST}:{PORT} (serving {HTML_FILE})")
    srv.serve_forever()
