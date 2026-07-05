import uuid
import json
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.llm import embed_text


async def retrieve_chunks(
    session: AsyncSession,
    workspace_id: uuid.UUID,
    query: str,
    k: int = 5,
) -> list[dict]:
    query_vec = await embed_text(query, task_type="RETRIEVAL_QUERY")

    # Build vector string literal
    vec_str = "[" + ",".join(str(v) for v in query_vec) + "]"
    ws_id_str = str(workspace_id)

    sql = text("""
        SELECT id, content, chunk_index, meta,
               embedding <=> CAST(:vec1 AS vector) AS distance
        FROM chunks
        WHERE workspace_id = CAST(:ws AS uuid)
          AND embedding IS NOT NULL
        ORDER BY embedding <=> CAST(:vec2 AS vector)
        LIMIT :k
    """)

    result = await session.execute(sql, {
        "vec1": vec_str,
        "vec2": vec_str,
        "ws": ws_id_str,
        "k": k,
    })

    rows = result.fetchall()
    return [
        {
            "id": str(row[0]),
            "content": row[1],
            "chunk_index": row[2],
            "meta": row[3] if row[3] else {},
            "distance": float(row[4]),
            "score": 1.0 / (1.0 + float(row[4])),
        }
        for row in rows
    ]
