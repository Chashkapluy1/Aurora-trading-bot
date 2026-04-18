#!/usr/bin/env python3
"""
Полная очистка и оптимизация базы данных aurora_x.db
- Удаляет старые данные
- Выполняет VACUUM для оптимизации
- Показывает статистику до и после
"""

import sqlite3
import argparse
from pathlib import Path
from datetime import datetime, timedelta

def format_size(size_bytes):
    """Форматирует размер в читаемый вид."""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"

def get_stats(db_path: str):
    """Получает статистику базы данных."""
    if not Path(db_path).exists():
        return None
    
    size_bytes = Path(db_path).stat().st_size
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    stats = {
        'size_bytes': size_bytes,
        'cycles': 0,
        'signals': 0,
        'trades_open': 0,
        'trades_closed': 0,
        'oldest_cycle': None,
        'newest_cycle': None
    }
    
    try:
        # Cycles
        cursor.execute("SELECT COUNT(*) FROM cycles")
        stats['cycles'] = cursor.fetchone()[0]
        
        if stats['cycles'] > 0:
            cursor.execute("SELECT MIN(timestamp) FROM cycles")
            result = cursor.fetchone()[0]
            stats['oldest_cycle'] = result
            
            cursor.execute("SELECT MAX(timestamp) FROM cycles")
            result = cursor.fetchone()[0]
            stats['newest_cycle'] = result
        
        # Signals
        cursor.execute("SELECT COUNT(*) FROM signals")
        stats['signals'] = cursor.fetchone()[0]
        
        # Trades
        cursor.execute("SELECT COUNT(*) FROM trades WHERE status = 'OPEN'")
        stats['trades_open'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM trades WHERE status = 'CLOSED'")
        stats['trades_closed'] = cursor.fetchone()[0]
        
    except sqlite3.OperationalError as e:
        print(f"⚠️  Ошибка при получении статистики: {e}")
    finally:
        conn.close()
    
    return stats

def print_stats(stats: dict, title: str = "СТАТИСТИКА"):
    """Выводит статистику в читаемом виде."""
    print("\n" + "=" * 70)
    print(f"📊 {title}")
    print("=" * 70)
    print(f"💾 Размер файла: {format_size(stats['size_bytes'])}")
    print(f"\n📋 Количество записей:")
    print(f"   Cycles:     {stats['cycles']:,}")
    print(f"   Signals:    {stats['signals']:,}")
    print(f"   Trades:")
    print(f"     ├─ Open:   {stats['trades_open']:,}")
    print(f"     └─ Closed: {stats['trades_closed']:,}")
    
    if stats['oldest_cycle']:
        print(f"\n📅 Временной диапазон cycles:")
        print(f"   Старейшая: {stats['oldest_cycle']}")
        if stats['newest_cycle']:
            print(f"   Новейшая:  {stats['newest_cycle']}")
    print("=" * 70)

def cleanup_database(db_path: str, days_to_keep: int = 7, vacuum: bool = True):
    """
    Выполняет полную очистку базы данных.
    
    Args:
        db_path: Путь к базе данных
        days_to_keep: Количество дней для хранения данных
        vacuum: Выполнить VACUUM после очистки
    """
    if not Path(db_path).exists():
        print(f"❌ База данных {db_path} не найдена!")
        return
    
    print("🚀 НАЧАЛО ОЧИСТКИ БАЗЫ ДАННЫХ")
    print("=" * 70)
    
    # Статистика ДО
    print("\n📊 Статистика ДО очистки:")
    stats_before = get_stats(db_path)
    if not stats_before:
        print("❌ Не удалось получить статистику!")
        return
    
    print_stats(stats_before, "СТАТИСТИКА ДО ОЧИСТКИ")
    
    # Подключение к базе
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cutoff_date = datetime.now() - timedelta(days=days_to_keep)
    cutoff_str = cutoff_date.strftime('%Y-%m-%d %H:%M:%S')
    
    print(f"\n🗑️  Удаление данных старше {days_to_keep} дней (до {cutoff_str})...")
    
    deleted = {
        'cycles': 0,
        'signals': 0,
        'trades': 0
    }
    
    try:
        # Удаление старых cycles
        cursor.execute(
            "SELECT COUNT(*) FROM cycles WHERE timestamp < ?",
            (cutoff_str,)
        )
        cycles_to_delete = cursor.fetchone()[0]
        
        if cycles_to_delete > 0:
            cursor.execute(
                "DELETE FROM cycles WHERE timestamp < ?",
                (cutoff_str,)
            )
            deleted['cycles'] = cursor.rowcount
            print(f"   ✅ Удалено {deleted['cycles']:,} cycles")
        else:
            print(f"   ℹ️  Нет старых cycles для удаления")
        
        # Удаление старых signals
        cursor.execute(
            "SELECT COUNT(*) FROM signals WHERE timestamp < ?",
            (cutoff_str,)
        )
        signals_to_delete = cursor.fetchone()[0]
        
        if signals_to_delete > 0:
            cursor.execute(
                "DELETE FROM signals WHERE timestamp < ?",
                (cutoff_str,)
            )
            deleted['signals'] = cursor.rowcount
            print(f"   ✅ Удалено {deleted['signals']:,} signals")
        else:
            print(f"   ℹ️  Нет старых signals для удаления")
        
        # Удаление старых закрытых trades
        cursor.execute(
            "SELECT COUNT(*) FROM trades WHERE status = 'CLOSED' AND exit_time < ?",
            (cutoff_str,)
        )
        trades_to_delete = cursor.fetchone()[0]
        
        if trades_to_delete > 0:
            cursor.execute(
                "DELETE FROM trades WHERE status = 'CLOSED' AND exit_time < ?",
                (cutoff_str,)
            )
            deleted['trades'] = cursor.rowcount
            print(f"   ✅ Удалено {deleted['trades']:,} closed trades")
        else:
            print(f"   ℹ️  Нет старых trades для удаления")
        
        conn.commit()
        
        total_deleted = sum(deleted.values())
        print(f"\n✅ Удалено всего: {total_deleted:,} записей")
        
        # VACUUM
        if vacuum and total_deleted > 0:
            print(f"\n🔧 Выполнение VACUUM для оптимизации базы данных...")
            print("   ⏳ Это может занять несколько минут для больших баз...")
            cursor.execute("VACUUM")
            conn.commit()
            print("   ✅ VACUUM завершён!")
        elif total_deleted == 0:
            print(f"\n⚠️  Нет данных для удаления, VACUUM пропущен")
        
        # Статистика ПОСЛЕ
        conn.close()
        
        print("\n📊 Статистика ПОСЛЕ очистки:")
        stats_after = get_stats(db_path)
        if stats_after:
            print_stats(stats_after, "СТАТИСТИКА ПОСЛЕ ОЧИСТКИ")
            
            # Сравнение
            size_freed = stats_before['size_bytes'] - stats_after['size_bytes']
            size_freed_pct = (size_freed / stats_before['size_bytes'] * 100) if stats_before['size_bytes'] > 0 else 0
            
            print("\n" + "=" * 70)
            print("📈 РЕЗУЛЬТАТЫ ОЧИСТКИ")
            print("=" * 70)
            print(f"   Размер до:    {format_size(stats_before['size_bytes'])}")
            print(f"   Размер после: {format_size(stats_after['size_bytes'])}")
            print(f"   Освобождено:  {format_size(size_freed)} ({size_freed_pct:.1f}%)")
            print(f"   Удалено записей: {total_deleted:,}")
            print("=" * 70)
            print("\n✅ ОЧИСТКА ЗАВЕРШЕНА УСПЕШНО!")
        
    except Exception as e:
        print(f"\n❌ ОШИБКА при очистке: {e}")
        import traceback
        traceback.print_exc()
        conn.rollback()
    finally:
        if conn:
            conn.close()

def main():
    parser = argparse.ArgumentParser(
        description="Полная очистка и оптимизация базы данных aurora_x.db",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Примеры использования:
  # Очистка с сохранением последних 7 дней
  python scripts/cleanup_db_full.py --days 7
  
  # Очистка с сохранением последних 14 дней
  python scripts/cleanup_db_full.py --days 14
  
  # Только статистика (без очистки)
  python scripts/cleanup_db_full.py --stats-only
  
  # Очистка без VACUUM (быстрее, но не освободит место)
  python scripts/cleanup_db_full.py --days 7 --no-vacuum
        """
    )
    parser.add_argument(
        "--db",
        default="aurora_x.db",
        help="Путь к базе данных (по умолчанию: aurora_x.db)"
    )
    parser.add_argument(
        "--days",
        type=int,
        default=7,
        help="Количество дней для хранения данных (по умолчанию: 7)"
    )
    parser.add_argument(
        "--no-vacuum",
        action="store_true",
        help="Не выполнять VACUUM (быстрее, но не освободит место на диске)"
    )
    parser.add_argument(
        "--stats-only",
        action="store_true",
        help="Показать только статистику, не выполнять очистку"
    )
    
    args = parser.parse_args()
    
    if args.stats_only:
        stats = get_stats(args.db)
        if stats:
            print_stats(stats, "ТЕКУЩАЯ СТАТИСТИКА")
        else:
            print(f"❌ База данных {args.db} не найдена!")
    else:
        cleanup_database(
            args.db,
            days_to_keep=args.days,
            vacuum=not args.no_vacuum
        )

if __name__ == "__main__":
    main()

