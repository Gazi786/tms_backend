# models/role_permission_model.py
from datetime import datetime
import pymysql
from app.core.db import SessionLocal


class RolePermissionModel:

    # ---------------------------------------------------------
    # ASSIGN PERMISSIONS TO ROLE
    # ---------------------------------------------------------
    @staticmethod
    def assign_permissions(role_id: int, permission_ids: list):
        conn = SessionLocal()
        cursor = conn.cursor()

        # Remove old permissions for this role
        cursor.execute("DELETE FROM role_permissions WHERE role_id = %s", (role_id,))

        # Insert new permissions
        for pid in permission_ids:
            cursor.execute("""
                INSERT INTO role_permissions (role_id, permission_id, assigned_at)
                VALUES (%s, %s, %s)
            """, (role_id, pid, datetime.now()))

        conn.commit()
        conn.close()
        return True

    # ---------------------------------------------------------
    # GET PERMISSIONS OF A ROLE
    # ---------------------------------------------------------
    @staticmethod
    def get_permissions_by_role(role_id: int):
        conn = SessionLocal()
        cursor = conn.cursor(pymysql.cursors.DictCursor)

        query = """
            SELECT rp.id, p.id AS permission_id, p.module_name, p.permission_name, p.description
            FROM role_permissions rp
            JOIN permissions p ON rp.permission_id = p.id
            WHERE rp.role_id = %s
        """

        cursor.execute(query, (role_id,))
        data = cursor.fetchall()

        conn.close()
        return data

    # ---------------------------------------------------------
    # REMOVE ALL PERMISSIONS FROM ROLE (optional helper)
    # ---------------------------------------------------------
    @staticmethod
    def remove_permissions(role_id: int):
        conn = SessionLocal()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM role_permissions WHERE role_id = %s", (role_id,))
        conn.commit()

        conn.close()
        return True
