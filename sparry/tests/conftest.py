import os
import tempfile

os.environ["SPARRY_MOCK"] = "1"
os.environ["SPARRY_DATA"] = tempfile.mkdtemp(prefix="sparry-test-")
