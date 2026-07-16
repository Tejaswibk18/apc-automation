import argparse
import sys
from src.core.automation import AFCAutomation
from src.utils.logger import Logger
from src.core.config_loader import ConfigLoader


def main():
    logger = Logger.setup()

    parser = argparse.ArgumentParser(
        description="AFC Automation Framework. Wraps and automates the execution of the AMD UEFI FW Config (AFC) tool across remote servers.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples of usage:
  python main.py -a dump
    (Runs 'fw_config.exe -p' or 'Afc.efi -o' to dump current BIOS options as XML/JSON)

  python main.py -a modify -m "AMDCBS.CPUCommonOptions.CoreWatchdog.CoreWatchdogTimerEnable=0x3" --reboot
    (Runs 'fw_config.exe -m' or 'Afc.efi -i' to modify settings and reboots the system)

  python main.py -a restore --reboot
    (Runs 'fw_config.exe -r' to restore BIOS default settings and reboots the system)

  python main.py -a version
    (Runs 'fw_config.exe -v' to print version details)
"""
    )
    parser.add_argument(
        "-a", "--action",
        choices=["dump", "modify", "restore", "version"],
        help="Action to execute. 'dump' (maps to AFC -p/-o to dump BIOS options), 'modify' (maps to AFC -m/-i to modify BIOS options), 'restore' (maps to AFC -r to restore BIOS default values), or 'version' (maps to AFC -v to display tool version)."
    )
    parser.add_argument(
        "-m", "--modify",
        nargs="+",
        help="One or more settings to modify in 'Option=Value' format (e.g. 'AMDCBS.CPUCommonOptions.CoreWatchdog.CoreWatchdogTimerEnable=0x3'). Only used when --action is 'modify'."
    )
    parser.add_argument(
        "-r", "--reboot",
        action="store_true",
        default=None,
        help="Reboot the remote host after applying changes (modify or restore) so that they take effect."
    )
    parser.add_argument(
        "--config",
        default="config/config.ini",
        help="Path to the config.ini file (defaults to config/config.ini)."
    )
    parser.add_argument(
        "--servers",
        default="config/servers.ini",
        help="Path to the servers.ini file (defaults to config/servers.ini)."
    )


    args = parser.parse_args()

    # Load configuration
    loader = ConfigLoader(config_file=args.servers)
    config = loader.load_config(config_file=args.config)

    # CLI overrides config
    if args.action:
        config["action"] = args.action
    if args.reboot is not None:
        config["reboot_after_apply"] = args.reboot
    if args.modify:
        config["options"] = {}
        for pair in args.modify:
            if "=" in pair:
                k, v = pair.split("=", 1)
                config["options"][k.strip()] = v.strip()
            else:
                logger.error(
                    f"Invalid modify pair '{pair}'. Must be in Key=Value format."
                )
                sys.exit(1)

    automation = AFCAutomation(
        logger,
        config=config,
        servers_file=args.servers
    )
    automation.run()


if __name__ == "__main__":
    main()