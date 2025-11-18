#!/usr/bin/env python3
"""
Datamine - AI Conversation Mining Tool

Main entry point for running the application.
"""

import sys
import argparse
from pathlib import Path

from src.database import init_db, get_db
from src.services import DataMineService
from src.config import settings


def setup_database():
    """Initialize the database."""
    print("Initializing database...")
    init_db()
    print("✓ Database initialized")


def sync_source(source: str, path: str):
    """Sync a specific data source."""
    print(f"\nSyncing {source} from {path}...")

    with get_db() as db:
        service = DataMineService(db)

        try:
            result = service.sync_source(source, path)

            print("\n✓ Sync completed successfully!")
            print(f"  Items processed: {result['items_processed']}")
            print(f"  Items added: {result['items_added']}")
            print(f"  Items updated: {result['items_updated']}")

        except Exception as e:
            print(f"\n✗ Sync failed: {e}")
            sys.exit(1)


def show_stats():
    """Display database statistics."""
    with get_db() as db:
        service = DataMineService(db)
        stats = service.get_statistics()

    print("\n=== Datamine Statistics ===\n")
    print(f"Total Conversations: {stats['total_conversations']}")
    print(f"Total Messages: {stats['total_messages']}")
    print(f"User Prompts: {stats['total_user_prompts']}")
    print(f"\nVector Store:")
    print(f"  Indexed Messages: {stats['vector_store']['total_messages']}")
    print(f"  Embedding Model: {stats['vector_store']['embedding_model']}")

    if stats['sources']:
        print(f"\nSources:")
        for source, count in stats['sources'].items():
            print(f"  {source}: {count} conversations")

    if stats['top_projects']:
        print(f"\nTop Projects:")
        for project in stats['top_projects'][:10]:
            print(f"  {project['name']}: {project['count']} conversations")


def run_server():
    """Start the API server."""
    import uvicorn
    from src.api import app

    print(f"Starting Datamine API server on {settings.api_host}:{settings.api_port}...")
    uvicorn.run(
        app,
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload
    )


def run_scheduler():
    """Start the auto-sync scheduler."""
    from src.sync_scheduler import SyncScheduler

    scheduler = SyncScheduler()
    try:
        scheduler.start()
    except KeyboardInterrupt:
        print("\nStopping scheduler...")
        scheduler.stop()


def main():
    parser = argparse.ArgumentParser(
        description='Datamine - AI Conversation Mining Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s setup                              # Initialize database
  %(prog)s sync claude_code /path/to/dir      # Sync Claude Code conversations
  %(prog)s stats                              # Show statistics
  %(prog)s server                             # Start API server
  %(prog)s scheduler                          # Start auto-sync scheduler
        """
    )

    parser.add_argument(
        'command',
        choices=['setup', 'sync', 'stats', 'server', 'scheduler'],
        help='Command to execute'
    )

    parser.add_argument(
        'source',
        nargs='?',
        choices=['claude_code', 'openai', 'anthropic', 'gemini'],
        help='Data source (required for sync command)'
    )

    parser.add_argument(
        'path',
        nargs='?',
        help='Path to data source (required for sync command)'
    )

    args = parser.parse_args()

    # Execute command
    if args.command == 'setup':
        setup_database()

    elif args.command == 'sync':
        if not args.source or not args.path:
            parser.error('sync command requires source and path arguments')
        sync_source(args.source, args.path)

    elif args.command == 'stats':
        show_stats()

    elif args.command == 'server':
        run_server()

    elif args.command == 'scheduler':
        run_scheduler()


if __name__ == '__main__':
    main()
