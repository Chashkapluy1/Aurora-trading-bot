#!/usr/bin/env python3
"""
Скрипт для очистки старых данных из базы данных aurora_x.db
Удаляет записи старше указанного количества дней.
"""

import asyncio
import aiosqlite
import argparse
from datetime import datetime, timedelta
from pathlib import Path

async def cleanup_database(db_path: str, days_to_keep: int = 30, dry_run: bool = False):
    """
    Очищает старые записи из базы данных.
    
    Args:
        db_path: Путь к базе данных
        days_to_keep: Количество дней для хранения данных
        dry_run: Если True, только показывает что будет удалено, не удаляет
    """
    if not Path(db_path).exists():
        print(f"❌ База данных {db_path} не найдена!")
        return
    
    # Размер до очистки
    size_before = Path(db_path).stat().st_size / (1024 ** 3)  # GB
    
    cutoff_date = datetime.now() - timedelta(days=days_to_keep)
    
    async with aiosqlite.connect(db_path) as db:
        # Получаем статистику
        async with db.execute("SELECT COUNT(*) FROM cycles") as cursor:
            cycles_count = (await cursor.fetchone())[0]
        
        async with db.execute("SELECT COUNT(*) FROM signals") as cursor:
            signals_count = (await cursor.fetchone())[0]
        
        async with db.execute("SELECT COUNT(*) FROM trades WHERE status = 'CLOSED'") as cursor:
            closed_trades_count = (await cursor.fetchone())[0]
        
        print(f"📊 Статистика базы данных {db_path}:")
        print(f"   Размер: {size_before:.2f} GB")
        print(f"   Cycles: {cycles_count:,}")
        print(f"   Signals: {signals_count:,}")
        print(f"   Closed trades: {closed_trades_count:,}")
        print(f"\n🗑️  Будет удалено (старше {days_to_keep} дней):")
        
        # Подсчёт что будет удалено
        async with db.execute(
            "SELECT COUNT(*) FROM cycles WHERE timestamp < ?",
            (cutoff_date,)
        ) as cursor:
            cycles_to_delete = (await cursor.fetchone())[0]
        
        async with db.execute(
            "SELECT COUNT(*) FROM signals WHERE timestamp < ?",
            (cutoff_date,)
        ) as cursor:
            signals_to_delete = (await cursor.fetchone())[0]
        
        async with db.execute(
            "SELECT COUNT(*) FROM trades WHERE status = 'CLOSED' AND exit_time < ?",
            (cutoff_date,)
        ) as cursor:
            trades_to_delete = (await cursor.fetchone())[0]
        
        print(f"   Cycles: {cycles_to_delete:,}")
        print(f"   Signals: {signals_to_delete:,}")
        print(f"   Closed trades: {trades_to_delete:,}")
        
        if dry_run:
            print("\n⚠️  DRY RUN - данные не удалены")
            return
        
        if cycles_to_delete == 0 and signals_to_delete == 0 and trades_to_delete == 0:
            print("\n✅ Нет данных для удаления")
            return
        
        # Удаление
        print("\n🗑️  Удаление старых данных...")
        
        if cycles_to_delete > 0:
            await db.execute(
                "DELETE FROM cycles WHERE timestamp < ?",
                (cutoff_date,)
            )
            print(f"   ✅ Удалено {cycles_to_delete:,} cycles")
        
        if signals_to_delete > 0:
            await db.execute(
                "DELETE FROM signals WHERE timestamp < ?",
                (cutoff_date,)
            )
            print(f"   ✅ Удалено {signals_to_delete:,} signals")
        
        if trades_to_delete > 0:
            await db.execute(
                "DELETE FROM trades WHERE status = 'CLOSED' AND exit_time < ?",
                (cutoff_date,)
            )
            print(f"   ✅ Удалено {trades_to_delete:,} closed trades")
        
        await db.commit()
        
        # VACUUM для уменьшения размера файла
        print("\n🔧 Выполнение VACUUM для оптимизации базы...")
        await db.execute("VACUUM")
        await db.commit()
        
        # Размер после очистки
        size_after = Path(db_path).stat().st_size / (1024 ** 3)  # GB
        freed = size_before - size_after
        
        print(f"\n✅ Очистка завершена!")
        print(f"   Размер до: {size_before:.2f} GB")
        print(f"   Размер после: {size_after:.2f} GB")
        print(f"   Освобождено: {freed:.2f} GB ({freed/size_before*100:.1f}%)")

async def show_stats(db_path: str):
    """Показывает статистику базы данных."""
    if not Path(db_path).exists():
        print(f"❌ База данных {db_path} не найдена!")
        return
    
    size = Path(db_path).stat().st_size / (1024 ** 3)  # GB
    
    async with aiosqlite.connect(db_path) as db:
        async with db.execute("SELECT COUNT(*) FROM cycles") as cursor:
            cycles = (await cursor.fetchone())[0]
        
        async with db.execute("SELECT COUNT(*) FROM signals") as cursor:
            signals = (await cursor.fetchone())[0]
        
        async with db.execute("SELECT COUNT(*) FROM trades WHERE status = 'OPEN'") as cursor:
            open_trades = (await cursor.fetchone())[0]
        
        async with db.execute("SELECT COUNT(*) FROM trades WHERE status = 'CLOSED'") as cursor:
            closed_trades = (await cursor.fetchone())[0]
        
        # Самые старые записи
        async with db.execute("SELECT MIN(timestamp) FROM cycles") as cursor:
            oldest_cycle = (await cursor.fetchone())[0]
        
        async with db.execute("SELECT MIN(timestamp) FROM signals") as cursor:
            oldest_signal = (await cursor.fetchone())[0]
        
        print(f"📊 Статистика базы данных {db_path}:")
        print(f"   Размер: {size:.2f} GB")
        print(f"   Cycles: {cycles:,}")
        print(f"   Signals: {signals:,}")
        print(f"   Open trades: {open_trades:,}")
        print(f"   Closed trades: {closed_trades:,}")
        print(f"   Самая старая cycle: {oldest_cycle}")
        print(f"   Самая старая signal: {oldest_signal}")

def main():
    parser = argparse.ArgumentParser(description="Очистка базы данных aurora_x.db")
    parser.add_argument(
        "--db",
        default="aurora_x.db",
        help="Путь к базе данных (по умолчанию: aurora_x.db)"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=30,
        help="Количество дней для хранения данных (по умолчанию: 30)"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Показать что будет удалено, но не удалять"
    )
    parser.add_argument(
        "--stats",
        action="store_true",
        help="Показать только статистику, не удалять"
    )
    
    args = parser.parse_args()
    
    if args.stats:
        asyncio.run(show_stats(args.db))
    else:
        asyncio.run(cleanup_database(args.db, args.days, args.dry_run))

if __name__ == "__main__":
    main()



