from __future__ import annotations
import argparse
import asyncio
import logging
import sys
from app.core.database import AsyncSessionLocal
from app.services.scenario_seed_service import ScenarioSeedService

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)],
)
logger = logging.getLogger("seed_scenarios")


async def main() -> None:
    parser = argparse.ArgumentParser(description="Seed spaceflight simulation scenarios into the database.")
    parser.add_argument("--all", action="store_true", help="Seed all scenarios")
    parser.add_argument("--scenario", type=str, help="Seed a specific scenario ID (e.g. SIM-EVA-FATIGUE-001)")
    parser.add_argument("--reset", action="store_true", help="Reset simulation data prior to seeding")

    args = parser.parse_args()

    if not (args.all or args.scenario or args.reset):
        parser.print_help()
        sys.exit(1)

    async with AsyncSessionLocal() as session:
        if args.reset:
            logger.info("Resetting existing simulation records...")
            cleared = await ScenarioSeedService.reset_all_simulation_data(session)
            logger.info("Simulation reset complete. Cleared %d mission(s).", cleared)

        if args.scenario:
            logger.info("Seeding specific scenario: %s", args.scenario)
            result = await ScenarioSeedService.seed_scenario(session, args.scenario)
            logger.info("Result: %s", result["message"])
            logger.info(
                "Created Mission=%s, Crew=%s, Members=%d, Assessments=%d, Alerts=%d, Notifications=%d",
                result["mission_id"],
                result["crew_id"],
                len(result["crew_member_ids"]),
                len(result["assessment_ids"]),
                len(result["alert_ids"]),
                len(result["notification_ids"]),
            )
        elif args.all:
            logger.info("Seeding all registered simulation scenarios...")
            results = await ScenarioSeedService.seed_all_scenarios(session)
            logger.info("Successfully seeded %d scenario(s).", len(results))
            for res in results:
                logger.info(
                    " - Scenario %s: Mission=%s, Assessments=%d, Alerts=%d",
                    res["scenario_id"],
                    res["mission_id"],
                    len(res["assessment_ids"]),
                    len(res["alert_ids"]),
                )


if __name__ == "__main__":
    asyncio.run(main())
