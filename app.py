"""Start file for the online dashboard. It also works on a laptop: streamlit run app.py"""

import sys
from pathlib import Path

# The online host does not install this project, so tell Python where its code is.
sys.path.insert(0, str(Path(__file__).parent / "src"))

from semiconductor_shock_monitor.dashboard import main  # noqa: E402

main()
