"""Local, offline lookup shared by the two historical productions."""
from pathlib import Path
import hashlib

def asset_path(directory, key, index, sentence):
    tag = hashlib.sha1(sentence.encode()).hexdigest()[:8]
    return Path(directory) / f'{key}{index}-{tag}.mp3'

def required(script, directory):
    for line in Path(script).read_text(encoding='utf8').splitlines():
        key, sentences = line.split('|')
        for index, text in enumerate(sentences.split('/')):
            yield asset_path(directory, key, index, text)
