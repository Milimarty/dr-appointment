from pprint import pprint

from art import tprint


def log(data):
    pprint("*" * 10)
    pprint(data)
    pprint("*" * 10)


def art_log(data):
    tprint(str(data), font="block", chr_ignore=True)
