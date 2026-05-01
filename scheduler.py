"""
Phase 4: APScheduler Configuration
Schedule daily analysis to run at 3:45 PM (after market close).
"""

import logging
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from datetime import datetime
from daily_analyzer import run_daily_analysis
from config import TIMEZONE

logger = logging.getLogger(__name__)

# Global scheduler instance
scheduler = None

# ============================================================================
# SCHEDULER FUNCTIONS
# ============================================================================

def start_scheduler():
    """
    Start the background scheduler.
    Schedules daily analysis at 3:45 PM (15:45).
    """
    global scheduler

    try:
        if scheduler is None:
            scheduler = BackgroundScheduler()

        # Remove existing job if it exists
        for job in scheduler.get_jobs():
            if job.name == 'daily_analysis':
                scheduler.remove_job(job.id)

        # Add daily analysis job
        # Run at 15:45 (3:45 PM) every day
        # NSE closes at 15:30, so 15:45 gives 15 min buffer for data availability
        scheduler.add_job(
            run_daily_analysis,
            trigger=CronTrigger(hour=15, minute=45, timezone=TIMEZONE),
            id='daily_analysis',
            name='daily_analysis',
            replace_existing=True
        )

        if not scheduler.running:
            scheduler.start()
            logger.info("✓ Scheduler started")
            logger.info(f"  Next run: {scheduler.get_job('daily_analysis').next_run_time}")
            return True
        else:
            logger.info("Scheduler already running")
            return True

    except Exception as e:
        logger.error(f"Failed to start scheduler: {str(e)}")
        return False

def stop_scheduler():
    """Stop the background scheduler."""
    global scheduler

    try:
        if scheduler and scheduler.running:
            scheduler.shutdown()
            logger.info("✓ Scheduler stopped")
            return True
        return False

    except Exception as e:
        logger.error(f"Failed to stop scheduler: {str(e)}")
        return False

def get_scheduler_status() -> dict:
    """Get current scheduler status."""
    global scheduler

    try:
        if scheduler is None:
            return {'status': 'not_initialized', 'running': False}

        if not scheduler.running:
            return {'status': 'stopped', 'running': False}

        job = scheduler.get_job('daily_analysis')
        if job:
            return {
                'status': 'running',
                'running': True,
                'next_run': job.next_run_time.isoformat() if job.next_run_time else None,
                'job_name': job.name
            }
        else:
            return {'status': 'running', 'running': True, 'next_run': None}

    except Exception as e:
        return {'status': 'error', 'error': str(e)}

def run_analysis_now():
    """
    Run daily analysis immediately (for testing).
    """
    try:
        logger.info("Running daily analysis now...")
        results = run_daily_analysis()
        logger.info(f"Analysis complete: {results}")
        return results

    except Exception as e:
        logger.error(f"Error running analysis: {str(e)}")
        return {'success': False, 'error': str(e)}

# ============================================================================
# TEST / DEMO
# ============================================================================

if __name__ == "__main__":
    """Test scheduler."""
    print("\n" + "="*80)
    print("PHASE 4: Testing Scheduler")
    print("="*80 + "\n")

    # Start scheduler
    print("Starting scheduler...")
    success = start_scheduler()

    if success:
        print("✓ Scheduler started\n")

        # Get status
        status = get_scheduler_status()
        print(f"Status: {status['status']}")
        print(f"Running: {status['running']}")
        print(f"Next run: {status.get('next_run', 'N/A')}\n")

        # Run analysis now (for testing)
        print("Running analysis now (test)...")
        results = run_analysis_now()
        print(f"✓ Analysis complete")
        print(f"  BUY signals: {results.get('buy_signals', 0)}")
        print(f"  SELL signals: {results.get('sell_signals', 0)}\n")

        # Stop scheduler
        print("Stopping scheduler...")
        stop_scheduler()
        print("✓ Scheduler stopped")
    else:
        print("✗ Failed to start scheduler")

    print("\n" + "="*80)
    print("Scheduler Test Complete!")
    print("="*80 + "\n")
