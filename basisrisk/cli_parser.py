"""An argument parser whose errors are one line on stderr, exit code 2."""
import argparse,sys

class Parser(argparse.ArgumentParser):
    def error(self,message):
        print(f'error: {" ".join(message.split())} (what each option means: {self.prog} --help)',file=sys.stderr); raise SystemExit(2)
