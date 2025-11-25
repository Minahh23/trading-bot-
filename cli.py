import argparse
from trading_agent.executor import ExecutionEngine, load_config


def main():
    p = argparse.ArgumentParser(description="Trading agent CLI")
    p.add_argument("--config", "-c", default="config.yaml", help="Path to config file")
    p.add_argument("--mode", "-m", choices=["dryrun", "live"], help="Override mode")
    p.add_argument("--once", action="store_true", help="Run one iteration and exit")
    args = p.parse_args()

    cfg = load_config(args.config)
    if args.mode:
        cfg["mode"] = args.mode

    engine = ExecutionEngine(cfg)
    if args.once:
        engine.start()
        engine.run_once()
        engine.stop()
    else:
        engine.run_loop()


if __name__ == "__main__":
    main()
