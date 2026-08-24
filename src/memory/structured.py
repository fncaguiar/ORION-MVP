"""Banco de dados relacional para fatos estruturados (SQLite)."""
import aiosqlite
from src.core.config import settings


class StructuredMemory:
    def __init__(self):
        self.db_path = settings.SQLITE_DB_PATH

    async def init_db(self):
        async with aiosqlite.connect(self.db_path) as db:
            # Verifica se a tabela já existe e se possui a constraint UNIQUE
            cursor = await db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='facts'"
            )
            table_exists = await cursor.fetchone() is not None

            if table_exists:
                # Verifica se a constraint UNIQUE(category, key) está presente
                cursor = await db.execute(
                    "PRAGMA index_list('facts')"
                )
                indexes = await cursor.fetchall()
                has_unique = any("sqlite_autoindex_facts_" in idx[1] and idx[2] == 1
                                 for idx in indexes)  # coluna 2 = unique flag
                # Alternativamente, verifica se existe um índice único
                cursor = await db.execute(
                    "SELECT sql FROM sqlite_master WHERE type='index' AND tbl_name='facts'"
                )
                index_defs = await cursor.fetchall()
                has_unique_constraint = any(
                    "unique" in (row[0] or "").lower() and "category" in (row[0] or "") and "key" in (row[0] or "")
                    for row in index_defs
                ) if index_defs else False

                if not has_unique_constraint:
                    # A tabela antiga não tem UNIQUE → precisamos recriá-la
                    print("⚠️  Migrando tabela 'facts' para adicionar UNIQUE(category, key)...")
                    # Cria nova tabela com a constraint
                    await db.execute("""
                        CREATE TABLE facts_new (
                            id INTEGER PRIMARY KEY AUTOINCREMENT,
                            category TEXT NOT NULL,
                            key TEXT NOT NULL,
                            value TEXT NOT NULL,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                            UNIQUE(category, key)
                        )
                    """)
                    # Copia dados da tabela antiga (removendo duplicatas, mantendo a última)
                    await db.execute("""
                        INSERT INTO facts_new (category, key, value, created_at)
                        SELECT category, key, value, MAX(created_at)
                        FROM facts
                        GROUP BY category, key
                    """)
                    # Remove tabela antiga e renomeia a nova
                    await db.execute("DROP TABLE facts")
                    await db.execute("ALTER TABLE facts_new RENAME TO facts")
                    await db.commit()
                    print("✅ Migração concluída.")
            else:
                # Cria a tabela nova diretamente
                await db.execute("""
                    CREATE TABLE facts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        category TEXT NOT NULL,
                        key TEXT NOT NULL,
                        value TEXT NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        UNIQUE(category, key)
                    )
                """)
                await db.commit()

    async def save_fact(self, category: str, key: str, value: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """INSERT INTO facts (category, key, value)
                   VALUES (?, ?, ?)
                   ON CONFLICT(category, key) DO UPDATE SET value = excluded.value,
                   created_at = CURRENT_TIMESTAMP""",
                (category, key, value)
            )
            await db.commit()

    async def get_fact(self, category: str, key: str) -> str | None:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT value FROM facts WHERE category = ? AND key = ?",
                (category, key)
            )
            row = await cursor.fetchone()
            return row[0] if row else None

    async def get_all_facts(self) -> list[dict]:
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT category, key, value FROM facts ORDER BY category, key"
            )
            rows = await cursor.fetchall()
            return [{"category": r[0], "key": r[1], "value": r[2]} for r in rows]