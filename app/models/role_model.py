# models/role_model.py
from datetime import datetime
from typing import List, Optional
import pymysql
from app.core.db import SessionLocal


class RoleModel:

    # ---------------------------------------------------------
    # CREATE ROLE
    # ---------------------------------------------------------
    @staticmethod
    def create_role(name: str, description: Optional[str] = None):
        conn = SessionLocal()
        cursor = conn.cursor()

        query = """
            INSERT INTO roles (name, description, created_at)
            VALUES (%s, %s, %s)
        """
        cursor.execute(query, (name, description, datetime.now()))
        conn.commit()

        role_id = cursor.lastrowid
        conn.close()
        return role_id

    # ---------------------------------------------------------
    # GET ALL ROLES
    # ---------------------------------------------------------
    @staticmethod
    def get_all_roles():
        conn = SessionLocal()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        query = "SELECT * FROM roles ORDER BY id DESC"
        cursor.execute(query)
        data = cursor.fetchall()

        conn.close()
        return data

    # ---------------------------------------------------------
    # GET ROLE BY ID
    # ---------------------------------------------------------
    @staticmethod
    def get_role_by_id(role_id: int):
        conn = SessionLocal()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        query = "SELECT * FROM roles WHERE id = %s"
        cursor.execute(query, (role_id,))
        data = cursor.fetchone()

        conn.close()
        return data

    # ---------------------------------------------------------
    # UPDATE ROLE
    # ---------------------------------------------------------
    @staticmethod
    def update_role(role_id: int, name: str, description: Optional[str]):
        conn = SessionLocal()
        cursor = conn.cursor()

        query = """
            UPDATE roles
            SET name = %s, description = %s
            WHERE id = %s
        """
        cursor.execute(query, (name, description, role_id))
        conn.commit()

        updated = cursor.rowcount
        conn.close()
        return updated > 0

    # ---------------------------------------------------------
    # DELETE ROLE
    # ---------------------------------------------------------
    @staticmethod
    def delete_role(role_id: int):
        conn = SessionLocal()
        cursor = conn.cursor()

        query = "DELETE FROM roles WHERE id = %s"
        cursor.execute(query, (role_id,))
        conn.commit()

        deleted = cursor.rowcount
        conn.close()
        return deleted > 0
