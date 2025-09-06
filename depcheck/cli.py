import os
import argparse


def parse_args():
    description = "A tool to check for unused dependencies in your project."
    parser = argparse.ArgumentParser(description=description)

    
    cwd = os.getcwd()
    default_path = cwd
    if os.path.basename(cwd) == "depcheck":
        default_path = os.path.abspath(os.path.join(cwd, os.pardir))
    parser.add_argument(
        "-p",
        "--path",
        default=default_path,
        help="Path to project directory (default: parent if in depcheck, else current working directory)",
        type=str,
        dest="path",
    )

    parser.add_argument(
        "-i",
        "--ignore",
        help="Comma-seperated list of dependencies to ignore",
        type=str,
        dest="ignore",
        default="",
    )

    parser.add_argument(
        "-d",
        "--dev",
        help="Include devDependencies in the check",
        action="store_true",
        dest="dev",
        default=False, 
    )

    parser.add_argument(
        "-r",
        "--reporter",
        help="Specify the reporter format (json, csv, xml, or plain)",
        type=str,
        choices=["json", "csv", "xml", "plain"],
        default="plain",
        dest="reporter",
    )
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version="depcheck 1.0.0",
        help="Show the version number and exit",
        dest="version",
    )

    return parser.parse_args() 

