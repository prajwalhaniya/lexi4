import logging

from dotenv import load_dotenv

from lexi4.cli import main

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
main()
