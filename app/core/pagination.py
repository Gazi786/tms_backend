from typing import Dict

def paginate_query(query, page: int = 1, limit: int = 20) -> Dict:
    total = query.count()
    items = query.offset((page-1)*limit).limit(limit).all()
    return {"total": total, "page": page, "limit": limit, "items": items}
