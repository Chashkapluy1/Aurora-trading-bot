#!/usr/bin/env python3
"""
Скрипт для показа статистики базы данных aurora_x.db
Использует стандартную библиотеку sqlite3 (не требует дополнительных зависимостей)
"""

import sqlite3
import argparse
from pathlib import Path
from datetime import datetime

def show_stats(db_path: str):
    """Показывает статистику базы данных."""
    if not Path(db_path).exists():
        print(f"❌ База данных {db_path} не найдена!")
        return
    
    size_bytes = Path(db_path).stat().st_size
    size_gb = size_bytes / (1024 ** 3)
    size_mb = size_bytes / (1024 ** 2)
    
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        # Статистика по таблицам
        tables = ['cycles', 'signals', 'trades']
        stats = {}
        
        for table in tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = cursor.fetchone()[0]
                stats[table] = count
            except sqlite3.OperationalError as e:
                print(f"⚠️  Таблица {table} не найдена: {e}")
                stats[table] = 0
        
        # Статистика по trades
        open_trades = 0
        closed_trades = 0
        if stats.get('trades', 0) > 0:
            try:
                cursor.execute("SELECT COUNT(*) FROM trades WHERE status = 'OPEN'")
                open_trades = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(*) FROM trades WHERE status = 'CLOSED'")
                closed_trades = cursor.fetchone()[0]
            except sqlite3.OperationalError:
                pass
        
        # Самые старые и новые записи
        oldest_cycle = None
        newest_cycle = None
        if stats.get('cycles', 0) > 0:
            try:
                cursor.execute("SELECT MIN(timestamp) FROM cycles")
                result = cursor.fetchone()[0]
                oldest_cycle = result if result else None
                
                cursor.execute("SELECT MAX(timestamp) FROM cycles")
                result = cursor.fetchone()[0]
                newest_cycle = result if result else None
            except sqlite3.OperationalError:
                pass
        
        oldest_signal = None
        newest_signal = None
        if stats.get('signals', 0) > 0:
            try:
                cursor.execute("SELECT MIN(timestamp) FROM signals")
                result = cursor.fetchone()[0]
                oldest_signal = result if result else None
                
                cursor.execute("SELECT MAX(timestamp) FROM signals")
                result = cursor.fetchone()[0]
                newest_signal = result if result else None
            except sqlite3.OperationalError:
                pass
        
        # Размер таблиц (приблизительно)
        table_sizes = {}
        for table in tables:
            try:
                cursor.execute(f"SELECT COUNT(*) FROM {table}")
                # Приблизительный размер: каждая запись ~1KB (очень грубая оценка)
                table_sizes[table] = stats[table] * 1024 / (1024 ** 3)  # GB
            except sqlite3.OperationalError:
                table_sizes[table] = 0
        
        # Вывод статистики
        print("=" * 60)
        print(f"📊 СТАТИСТИКА БАЗЫ ДАННЫХ: {db_path}")
        print("=" * 60)
        print(f"\n💾 Размер файла:")
        print(f"   {size_gb:.2f} GB ({size_mb:.2f} MB)")
        print(f"   {size_bytes:,} байт")
        
        print(f"\n📋 Количество записей:")
        print(f"   Cycles:     {stats.get('cycles', 0):,}")
        print(f"   Signals:    {stats.get('signals', 0):,}")
        print(f"   Trades:     {stats.get('trades', 0):,}")
        if stats.get('trades', 0) > 0:
            print(f"     ├─ Open:   {open_trades:,}")
            print(f"     └─ Closed: {closed_trades:,}")
        
        print(f"\n📅 Временной диапазон:")
        if oldest_cycle:
            print(f"   Cycles:")
            print(f"     ├─ Старейшая: {oldest_cycle}")
            if newest_cycle:
                print(f"     └─ Новейшая: {newest_cycle}")
        
        if oldest_signal:
            print(f"   Signals:")
            print(f"     ├─ Старейшая: {oldest_signal}")
            if newest_signal:
                print(f"     └─ Новейшая: {newest_signal}")
        
        print(f"\n📊 Приблизительный размер таблиц:")
        total_table_size = sum(table_sizes.values())
        for table, size in table_sizes.items():
            if size > 0:
                percentage = (size / size_gb * 100) if size_gb > 0 else 0
                print(f"   {table:10s}: {size:.2f} GB ({percentage:.1f}%)")
        print(f"   {'Итого':10s}: {total_table_size:.2f} GB")
        
        # Дополнительная информация
        print(f"\n🔍 Дополнительная информация:")
        cursor.execute("PRAGMA page_count")
        page_count = cursor.fetchone()[0]
        cursor.execute("PRAGMA page_size")
        page_size = cursor.fetchone()[0]
        db_size_from_pages = (page_count * page_size) / (1024 ** 3)
        print(f"   Страниц в БД: {page_count:,}")
        print(f"   Размер страницы: {page_size:,} байт")
        print(f"   Размер (из PRAGMA): {db_size_from_pages:.2f} GB")
        
        print("\n" + "=" * 60)
        
    except Exception as e:
        print(f"❌ Ошибка при получении статистики: {e}")
        import traceback
        traceback.print_exc()
    finally:
        conn.close()

def main():
    parser = argparse.ArgumentParser(description="Статистика базы данных aurora_x.db")
    parser.add_argument(
        "--db",
        default="aurora_x.db",
        help="Путь к базе данных (по умолчанию: aurora_x.db)"
    )
    
    args = parser.parse_args()
    show_stats(args.db)

if __name__ == "__main__":
    main()



