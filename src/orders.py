"""Gestión de pedidos y facturación sobre SQLite."""

import csv
import hashlib
import hmac
import logging
import os
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from decimal import Decimal

logger = logging.getLogger(__name__)

DB_PATH = "orders.db"
PAYMENT_TERM_DAYS = 30


def _connect():
    return closing(sqlite3.connect(DB_PATH))


def init_db():
    with _connect() as conn, conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS orders ("
            "id INTEGER PRIMARY KEY, customer TEXT, status TEXT, "
            "total TEXT, paid TEXT, issued TEXT)"
        )


def create_order(customer, total, lines=None):
    if not isinstance(total, Decimal):
        raise TypeError("total debe ser decimal.Decimal")
    lines = {} if lines is None else dict(lines)
    lines["created"] = date.today().isoformat()
    with _connect() as conn, conn:
        cursor = conn.execute(
            "INSERT INTO orders (customer, status, total, paid, issued) "
            "VALUES (?, 'open', ?, ?, ?)",
            (customer, str(total), "0", date.today().isoformat()),
        )
        order_id = cursor.lastrowid
    return order_id, lines


def orders_by_status(status):
    with _connect() as conn:
        return conn.execute(
            "SELECT * FROM orders WHERE status = ?", (status,)
        ).fetchall()


def customer_email(order_id):
    with _connect() as conn:
        row = conn.execute(
            "SELECT customer FROM orders WHERE id = ?", (order_id,)
        ).fetchone()
    if row is None:
        raise LookupError(f"El pedido {order_id} no existe")
    return row[0] + "@example.com"


def is_fully_paid(order):
    total = Decimal(order[3])
    paid = Decimal(order[4])
    return paid >= total


def is_overdue(order):
    issued = date.fromisoformat(order[5])
    due = issued + timedelta(days=PAYMENT_TERM_DAYS)
    return date.today() > due


def largest_order(orders):
    if not orders:
        return None
    return max(orders, key=lambda order: Decimal(order[3]))


def cancel_order(order_id):
    with _connect() as conn:
        try:
            with conn:
                conn.execute(
                    "UPDATE orders SET status = 'cancelled' WHERE id = ?", (order_id,)
                )
        except sqlite3.Error:
            logger.exception("No se pudo cancelar el pedido %s", order_id)
            return False
    return True


def verify_webhook(payload, signature):
    secret = os.environ.get("WEBHOOK_SECRET")
    if secret is None:
        raise RuntimeError("La variable de entorno WEBHOOK_SECRET no está definida")
    expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature)


def export_csv(orders, path):
    with open(path, "w", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["id", "customer", "status", "total"])
        for order in orders:
            writer.writerow(order[:4])


if __name__ == "__main__":
    init_db()
    order_id, _ = create_order("ana", Decimal("99.90"))
    print(orders_by_status("open"))
    print(customer_email(order_id))
    export_csv(orders_by_status("open"), "orders.csv")
