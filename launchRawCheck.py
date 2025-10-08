#!/usr/bin/python
from Tkinter import *
import ttk
import tkFileDialog
import ScrolledText
import os
import sys
import rawCheckLib
########################################################################
class RedirectText(object):
    def __init__(self, text_ctrl):
        self.output = text_ctrl

    def write(self, string):
        self.output.insert(END, string)


########################################################################
class MyApp(object):
    def __init__(self, top):
        self.top = top
        self.top.title("Raw Data Analysis Tool")

        self.btnAnalyse = Button(top, text="2. Analyse", width=15, command=self.analyseData)

        self.btnReset = Button(top, text="3. Reset", width=15, command=self.reset)

        self.btnBrowse = Button(top, text="1. Select", width=15, command=self.openFileDialog)

        self.entryFile = Entry(top, width=96)

        self.textReport = ScrolledText.ScrolledText(top, width=96, height=40, relief="solid", borderwidth=2)

        self.btnExit = Button(top, text="Exit", width=15, command=exit)

        # redirect stdout
        redir = RedirectText(self.textReport)
        sys.stdout = redir

        self.btnBrowse.grid(row=0, column=0)
        self.entryFile.grid(row=0, column=1)
        self.btnAnalyse.grid(row=1, column=0)
        self.btnReset.grid(row=2, column=0)
        self.textReport.grid(row=1, column=1)
        self.btnExit.grid(row=3, column=1, sticky=E)

    def openFileDialog(self):
        name= tkFileDialog.askopenfilename()
        self.entryFile.delete(0, 'end')
        self.entryFile.insert(END, name)

    def analyseData(self):
        self.top.update()
        rawCheckLib.startProcess(self.entryFile.get())
        
    def reset(self):
        self.textReport.delete(0.0, END)
        self.entryFile.delete(0, 'end')
        os.system('clear')

    def exit(self):
        exit()

if __name__ == "__main__":
    top = Tk()
    top.geometry("1200x800")
    app = MyApp(top)
    top.mainloop()
