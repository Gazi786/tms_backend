# models/permission_model.py
from datetime import datetime
from typing import Optional, List
import pymysql
from app.core.db import SessionLocal


class PermissionModel:

    # ---------------------------------------------------------
    # CREATE PERMISSION
    # ---------------------------------------------------------
    @staticmethod
    def create_permission(module_name: str, permission_name: str, description: Optional[str] = None):
        conn = SessionLocal()
        cursor = conn.cursor()

        query = """
            INSERT INTO permissions (module_name, permission_name, description, created_at)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(query, (module_name, permission_name, description, datetime.now()))
        conn.commit()

        permission_id = cursor.lastrowid
        conn.close()
        return permission_id

    # ---------------------------------------------------------
    # GET ALL PERMISSIONS
    # ---------------------------------------------------------
    @staticmethod
    def get_all_permissions():
        conn = SessionLocal()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        query = "SELECT * FROM permissions ORDER BY id DESC"
        cursor.execute(query)
        data = cursor.fetchall()

        conn.close()
        return data

    # ---------------------------------------------------------
    # GET PERMISSION BY ID
    # ---------------------------------------------------------
    @staticmethod
    def get_permission_by_id(permission_id: int):
        conn = SessionLocal()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        query = "SELECT * FROM permissions WHERE id = %s"
        cursor.execute(query, (permission_id,))
        data = cursor.fetchone()

        conn.close()
        return data

    # ---------------------------------------------------------
    # UPDATE PERMISSION
    # ---------------------------------------------------------
    @staticmethod
    def update_permission(permission_id: int, module_name: str, permission_name: str, description: Optional[str]):
        conn = SessionLocal()
        cursor = conn.cursor()

        query = """
            UPDATE permissions
            SET module_name = %s, permission_name = %s, description = %s
            WHERE id = %s
        """
        cursor.execute(query, (module_name, permission_name, description, permission_id))
        conn.commit()

        updated = cursor.rowcount
        conn.close()
        return updated > 0

    # ---------------------------------------------------------
    # DELETE PERMISSION
    # ---------------------------------------------------------
    @staticmethod
    def delete_permission(permission_id: int):
        conn = SessionLocal()
        cursor = conn.cursor()

        query = "DELETE FROM permissions WHERE id = %s"
        cursor.execute(query, (permission_id,))
        conn.commit()

        deleted = cursor.rowcount
        conn.close()
        return deleted > 0
