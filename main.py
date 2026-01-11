#!/usr/bin/env python3
"""
CrowdStrike Performance Testing POC

Cross-platform system performance testing tool to measure impact
before and after CrowdStrike installation by simulating user
activities and collecting system metrics.

Usage:
    python main.py                    # Run default 20-minute test
    python main.py --duration 5       # Run 5-minute test
    python main.py --skip-email       # Skip sending summary email
    python main.py --dry-run          # Show what would be done
"""

import argparse
import logging
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any

from core.platform_detector import PlatformDetector
from core.metrics_collector import MetricsCollector
from core.report_generator import ReportGenerator
from activities.email import get_email_activity
from activities.browser.url_navigation import URLNavigationActivity
from activities.browser.search_activity import SearchActivity
from activities.email.summary_email import SummaryEmailSender
from config import DEFAULT_CONFIG


def setup_logging() -> logging.Logger:
    """Configure logging for the test session."""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    log_file = log_dir / f"test_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"

    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )

    return logging.getLogger(__name__)


def run_email_activity(
    metrics_collector: MetricsCollector,
    cycle_count: int,
    logger: logging.Logger
) -> Dict[str, Any]:
    """Run email activity and return result."""
    logger.info("Running email activity...")
    metrics_collector.mark_activity("email", "start")

    try:
        email_activity = get_email_activity()
        email_activity.setup()
        result = email_activity.execute(
            recipient="test@example.com",
            subject=f"Performance Test Cycle {cycle_count}",
            body=f"This is test cycle {cycle_count} at {datetime.now()}"
        )
        email_activity.teardown()
        logger.info(f"Email activity completed in {result['duration_seconds']:.2f}s")
        return result
    except Exception as e:
        logger.error(f"Email activity failed: {e}")
        return {
            "activity": "send_email",
            "success": False,
            "error": str(e),
            "duration_seconds": 0
        }
    finally:
        metrics_collector.mark_activity("email", "end")


def run_browser_activities(
    metrics_collector: MetricsCollector,
    logger: logging.Logger
) -> List[Dict[str, Any]]:
    """Run browser activities and return results."""
    results = []

    # URL Navigation
    logger.info("Running URL navigation activity...")
    metrics_collector.mark_activity("url_navigation", "start")

    try:
        url_activity = URLNavigationActivity()
        url_activity.setup()
        url_results = url_activity.execute()
        results.extend(url_results)
        url_activity.teardown()
        logger.info(f"URL navigation completed: {len(url_results)} pages visited")
    except Exception as e:
        logger.error(f"URL navigation failed: {e}")
        results.append({
            "activity": "url_navigation",
            "success": False,
            "error": str(e),
            "duration_seconds": 0
        })
    finally:
        metrics_collector.mark_activity("url_navigation", "end")

    time.sleep(DEFAULT_CONFIG.between_activities_delay)

    # Web Search
    logger.info("Running search activity...")
    metrics_collector.mark_activity("web_search", "start")

    try:
        search_activity = SearchActivity()
        search_results = search_activity.execute()
        results.extend(search_results)
        logger.info(f"Search activity completed: {len(search_results)} searches")
    except Exception as e:
        logger.error(f"Search activity failed: {e}")
        results.append({
            "activity": "web_search",
            "success": False,
            "error": str(e),
            "duration_seconds": 0
        })
    finally:
        metrics_collector.mark_activity("web_search", "end")

    return results


def run_test_cycle(
    cycle_count: int,
    metrics_collector: MetricsCollector,
    logger: logging.Logger
) -> List[Dict[str, Any]]:
    """Run a complete test cycle with all activities."""
    logger.info(f"=== Starting test cycle {cycle_count} ===")
    results = []

    # Email Activity
    email_result = run_email_activity(metrics_collector, cycle_count, logger)
    results.append(email_result)

    time.sleep(DEFAULT_CONFIG.between_activities_delay)

    # Browser Activities
    browser_results = run_browser_activities(metrics_collector, logger)
    results.extend(browser_results)

    logger.info(f"=== Cycle {cycle_count} complete ===")
    return results


def main() -> int:
    """Main entry point for the test orchestrator."""
    parser = argparse.ArgumentParser(
        description="CrowdStrike Performance Testing POC"
    )
    parser.add_argument(
        "--duration",
        type=int,
        default=DEFAULT_CONFIG.default_test_duration_minutes,
        help=f"Test duration in minutes (default: {DEFAULT_CONFIG.default_test_duration_minutes})"
    )
    parser.add_argument(
        "--skip-email",
        action="store_true",
        help="Skip sending summary email"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be done without executing"
    )
    args = parser.parse_args()

    # Setup logging
    logger = setup_logging()

    # Platform detection
    detector = PlatformDetector()
    logger.info(f"Detected platform: {detector.platform.value}")
    logger.info(f"Test duration: {args.duration} minutes")

    if args.dry_run:
        logger.info("DRY RUN - would perform the following:")
        logger.info("  1. Start metrics collection (CPU, memory, disk I/O, network)")
        logger.info("  2. Run test cycles with email and browser activities")
        logger.info("  3. Generate JSON report")
        if not args.skip_email:
            logger.info(f"  4. Send summary to {DEFAULT_CONFIG.summary_email_recipient}")
        return 0

    # Initialize components
    metrics_collector = MetricsCollector(
        interval_seconds=DEFAULT_CONFIG.metrics_interval_seconds
    )
    report_generator = ReportGenerator()
    all_results: List[Dict[str, Any]] = []

    try:
        # Start metrics collection
        logger.info("Starting metrics collection...")
        metrics_collector.start_collection()

        # Run test cycles for specified duration
        test_start = time.time()
        test_duration = args.duration * 60  # Convert to seconds
        cycle_count = 0

        while (time.time() - test_start) < test_duration:
            cycle_count += 1
            cycle_results = run_test_cycle(cycle_count, metrics_collector, logger)
            all_results.extend(cycle_results)

            # Pause between cycles
            remaining = test_duration - (time.time() - test_start)
            if remaining > DEFAULT_CONFIG.between_cycles_delay:
                logger.info(
                    f"Pausing {DEFAULT_CONFIG.between_cycles_delay}s before next cycle..."
                )
                time.sleep(DEFAULT_CONFIG.between_cycles_delay)

        # Stop metrics collection
        logger.info("Stopping metrics collection...")
        metrics_collector.stop_collection()

        # Generate report
        logger.info("Generating report...")
        metrics_summary = metrics_collector.get_summary_statistics()
        report = report_generator.generate_report(metrics_summary, all_results)

        # Save JSON report
        report_path = report_generator.save_json_report(report)
        logger.info(f"Report saved to: {report_path}")

        # Send summary email
        if not args.skip_email:
            logger.info("Sending summary email...")
            email_body = report_generator.generate_email_body(report)
            summary_sender = SummaryEmailSender(
                recipient=DEFAULT_CONFIG.summary_email_recipient
            )
            email_result = summary_sender.send_summary(email_body)
            all_results.append(email_result)
            logger.info("Summary email sent!")

        # Final summary
        logger.info("=== Test Complete ===")
        logger.info(f"Total activities performed: {len(all_results)}")
        logger.info(f"Test cycles completed: {cycle_count}")
        logger.info(f"Report saved to: {report_path}")

        return 0

    except KeyboardInterrupt:
        logger.info("Test interrupted by user")
        metrics_collector.stop_collection()
        return 1
    except Exception as e:
        logger.error(f"Test failed with error: {e}")
        metrics_collector.stop_collection()
        raise


if __name__ == "__main__":
    sys.exit(main())
