from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.lsa import LsaSummarizer
from sumy.nlp.stemmers import Stemmer
from sumy.utils import get_stop_words
from bs4 import BeautifulSoup
import nltk
import re

nltk.download('punkt_tab', quiet=True)


class Summary():
    """Summary
    Use the sumy implementation of the Latent Semantic Analysis
    to return a supplied number of summary sentences. This is
    slightly taxing, (O(n^3)), but on modern CPUs quick enough
    to be feasible.

    Args:
        text: str = The text you wish to process, HTML format.
        match_attributes: list = List of HTML attributes to look
        at for content. (default: p, h[1-5], li)
        length: int = Length of summary in sentences. (default: 4)
    """
    def __init__(self, 
                 text: str,
                 match_attributes: list = [ 'p','h1','h2','h3','h4','li' ],
                 length: int = 4
                ):
        self.text = text
        self.match_attributes = match_attributes
        self.length = length

    def summarize(self) -> str:
        soup = BeautifulSoup(self.text,'html.parser')
        cleaned = soup.find_all(self.match_attributes)
        
        # Regex re-processing
        cleaned = re.sub(r'\[[0-9]*\]', ' ', cleaned)
        cleaned = re.sub(r'\s+', ' ', cleaned)
        cleaned = re.sub('[^a-zA-Z]', ' ', cleaned)

        processed_text = ' '.join([element.get_text(strip=True) for element in cleaned])

        parser = PlaintextParser.from_string(processed_text, Tokenizer("english"))
        summarizer = LsaSummarizer(Stemmer("english"))
        summarizer.stop_words = get_stop_words("english")
        return ' '.join([str(x) for x in summarizer(parser.document, self.length)])
