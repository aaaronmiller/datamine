import schedule
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict

from src.database import get_db
from src.services import DataMineService
from src.config import settings


class SyncScheduler:
    """Automated sync scheduler for periodic data updates."""

    def __init__(self):
        self.sources = self._load_sources()
        self.running = False

    def _load_sources(self) -> List[Dict[str, str]]:
        """Load configured data sources."""
        sources = []

        if settings.claude_code_dir:
            sources.append({
                'name': 'claude_code',
                'path': settings.claude_code_dir
            })

        if settings.openai_export_dir:
            sources.append({
                'name': 'openai',
                'path': settings.openai_export_dir
            })

        if settings.anthropic_export_dir:
            sources.append({
                'name': 'anthropic',
                'path': settings.anthropic_export_dir
            })

        if settings.gemini_export_dir:
            sources.append({
                'name': 'gemini',
                'path': settings.gemini_export_dir
            })

        return sources

    def sync_all_sources(self):
        """Sync all configured sources."""
        print(f"\n[{datetime.now().isoformat()}] Starting scheduled sync...")

        if not self.sources:
            print("No sources configured. Please set source directories in .env file.")
            return

        results = []
        with get_db() as db:
            service = DataMineService(db)

            for source in self.sources:
                try:
                    print(f"\nSyncing {source['name']} from {source['path']}...")
                    result = service.sync_source(source['name'], source['path'])

                    print(f"  ✓ Processed: {result['items_processed']}")
                    print(f"  ✓ Added: {result['items_added']}")
                    print(f"  ✓ Updated: {result['items_updated']}")

                    results.append({
                        'source': source['name'],
                        'success': True,
                        'result': result
                    })

                except Exception as e:
                    print(f"  ✗ Error syncing {source['name']}: {e}")
                    results.append({
                        'source': source['name'],
                        'success': False,
                        'error': str(e)
                    })

        print(f"\n[{datetime.now().isoformat()}] Sync completed.")
        print(f"Successful: {sum(1 for r in results if r['success'])}/{len(results)}")

        return results

    def start(self):
        """Start the scheduler."""
        if not settings.auto_sync_enabled:
            print("Auto-sync is disabled. Set AUTO_SYNC_ENABLED=true in .env to enable.")
            return

        self.running = True
        interval_hours = settings.sync_interval_hours

        print(f"Starting auto-sync scheduler (every {interval_hours} hours)...")
        print(f"Configured sources: {len(self.sources)}")

        # Run initial sync
        self.sync_all_sources()

        # Schedule periodic syncs
        schedule.every(interval_hours).hours.do(self.sync_all_sources)

        # Keep running
        while self.running:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

    def stop(self):
        """Stop the scheduler."""
        self.running = False
        schedule.clear()


def main():
    """Run the sync scheduler as a standalone service."""
    scheduler = SyncScheduler()

    try:
        scheduler.start()
    except KeyboardInterrupt:
        print("\nStopping scheduler...")
        scheduler.stop()


if __name__ == '__main__':
    main()
