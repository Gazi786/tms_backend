# scripts/seed_rbac.py

from app.core.db import Base, engine, SessionLocal
from app.models.permission_orm import Permission
from app.models.role_orm import Role
from app.models.role_permission_orm import RolePermission

db = SessionLocal()

print("\n Seeding RBAC (Roles + Permissions)...")

# -------------------------------------------------------------
# 1. FIXED PERMISSIONS (PDF STANDARD)
# -------------------------------------------------------------
permissions = [
    # Users Module
    ("users", "users.create", "Create new user"),
    ("users", "users.view", "View list of users"),
    ("users", "users.update", "Update a user"),
    ("users", "users.deactivate", "Deactivate user account"),
    ("users", "users.force_logout", "Force logout a user"),

    # Roles Module
    ("roles", "roles.create", "Create a role"),
    ("roles", "roles.view", "View role list"),
    ("roles", "roles.update", "Update role"),
    ("roles", "roles.delete", "Delete role"),

    # Permissions Module
    ("permissions", "permissions.create", "Create permission"),
    ("permissions", "permissions.view", "View permission"),
    ("permissions", "permissions.update", "Update permission"),
    ("permissions", "permissions.delete", "Delete permission"),

    # Role-Permission Module
    ("role_permissions", "role_permission.assign", "Assign permissions to a role"),
    ("role_permissions", "role_permission.view", "View permissions of a role"),
]

permission_ids = {}

for module_name, perm_name, desc in permissions:
    existing = db.query(Permission).filter(Permission.permission_name == perm_name).first()

    if existing:
        permission_ids[perm_name] = existing.id
    else:
        p = Permission(
            module_name=module_name,
            permission_name=perm_name,
            description=desc
        )
        db.add(p)
        db.commit()
        db.refresh(p)
        permission_ids[perm_name] = p.id

print("✅ Permissions seeded.")

# -------------------------------------------------------------
# 2. CREATE DEFAULT ROLES
# -------------------------------------------------------------
roles = {
    "Super Admin": "System owner with all permissions",
    "Admin": "Backend administrator",
    "Manager": "Team leader",
    "Employee": "Restricted user"
}

role_ids = {}

for role_name, desc in roles.items():
    existing = db.query(Role).filter(Role.name == role_name).first()
    if existing:
        role_ids[role_name] = existing.id
    else:
        r = Role(name=role_name, description=desc)
        db.add(r)
        db.commit()
        db.refresh(r)
        role_ids[role_name] = r.id

print("✅ Roles seeded.")

# -------------------------------------------------------------
# 3. ASSIGN ALL PERMISSIONS TO SUPER ADMIN
# -------------------------------------------------------------
super_admin_id = role_ids["Super Admin"]

# delete old assignments
db.query(RolePermission).filter(RolePermission.role_id == super_admin_id).delete()

for perm_id in permission_ids.values():
    rp = RolePermission(role_id=super_admin_id, permission_id=perm_id)
    db.add(rp)

db.commit()

print("🔥 Super Admin → ALL permissions assigned.")

# -------------------------------------------------------------
# 4. Basic assignment for admin/manager/employee
# -------------------------------------------------------------
admin_id = role_ids["Admin"]
manager_id = role_ids["Manager"]
employee_id = role_ids["Employee"]

def assign(role_id, perm_list):
    db.query(RolePermission).filter(RolePermission.role_id == role_id).delete()

    for perm_key in perm_list:
        rp = RolePermission(role_id=role_id, permission_id=permission_ids[perm_key])
        db.add(rp)

    db.commit()


# Admin Permissions (almost full)
assign(admin_id, [
    "users.create", "users.view", "users.update",
    "roles.create", "roles.view", "roles.update",
    "permissions.view",
    "role_permission.assign", "role_permission.view"
])

# Manager Permissions (limited)
assign(manager_id, [
    "users.view",
    "role_permission.view"
])

# Employee Permissions (very limited)
assign(employee_id, [
    "users.view"
])


print(" RBAC Seeding Completed Successfully!")
db.close()
