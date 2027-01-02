"""Escolha transitória das ações do Finder e do Explorador, antes de criar saídas."""
from pathlib import Path
import os
import subprocess
import sys

IMAGES = frozenset('.jpg .jpeg .png .webp .bmp .tif .tiff .heic .heif'.split())
TITLE = 'SamuelOCR · Privacidade das fotos'
OPTIONS = {
    'padrao': 'Sem GPS',
    'sensivel': 'Incluir GPS',
}
DESCRIPTIONS = (
    'Sem GPS — dados da câmera, captura, autoria e software, quando disponíveis.',
    'Incluir GPS — adiciona as coordenadas exatas da foto, se disponíveis.',
)


def prompt(count):
    target = 'esta imagem' if count == 1 else f'as {count} imagens selecionadas'
    return (f'Quais metadados incluir no Markdown para {target}?\n\n'
            + '\n'.join(DESCRIPTIONS)
            + '\n\nA escolha vale só desta vez. O original fica intacto. '
              'O nome do arquivo e o texto lido podem conter dados pessoais.')


# O AppleScript é constante. Nenhum caminho ou conteúdo entra no diálogo.
SCRIPT = """
on run argv
    set windowTitle to item 1 of argv
    set messageText to item 2 of argv
    set standardLabel to item 3 of argv
    set sensitiveLabel to item 4 of argv
    try
        set reply to display dialog messageText with title windowTitle buttons {sensitiveLabel, "Cancelar", standardLabel} default button 3 cancel button 2
        return button returned of reply
    on error number -128
        return "cancelar"
    end try
end run
"""


def mac(message):
    result = subprocess.run(['/usr/bin/osascript','-e',SCRIPT,TITLE,message,*OPTIONS.values()],
                            capture_output=True, encoding='utf8', check=True)
    return result.stdout.strip()


def windows(message):
    import tkinter as tk
    from tkinter import ttk
    root = tk.Tk()
    root.title(TITLE)
    root.resizable(False,False)
    frame = ttk.Frame(root,padding=20)
    frame.grid()
    ttk.Label(frame,text=message,wraplength=440,justify='left').grid(
        row=0,column=0,columnspan=2,sticky='w',pady=(0,12))
    selected = tk.StringVar(root,value=OPTIONS['padrao'])
    answer = []
    for i,label in enumerate(OPTIONS.values(),1):
        radio = ttk.Radiobutton(frame,text=label,value=label,variable=selected)
        radio.grid(row=i,column=0,columnspan=2,sticky='w',pady=3)
        if label==OPTIONS['padrao']:
            radio.focus_set()

    def accept(event=None):
        answer.append(selected.get())
        root.destroy()

    cancel = ttk.Button(frame,text='Cancelar',command=root.destroy)
    cancel.grid(row=3,column=0,sticky='e',pady=(14,0))
    ttk.Button(frame,text='Continuar',command=accept).grid(row=3,column=1,padx=(8,0),pady=(14,0))
    root.bind('<Escape>',lambda event:root.destroy())
    root.bind('<Return>',lambda event:root.destroy() if event.widget is cancel else accept())
    root.mainloop()
    return answer[0] if answer else 'cancelar'


def choose(files):
    count = sum(Path(p).suffix.lower() in IMAGES for p in files)
    if not count or os.environ.get('SAMUELOCR_TESTE_INSTALADOR')=='1':
        return 'padrao'
    label = (mac if sys.platform=='darwin' else windows)(prompt(count))
    return next((code for code,name in OPTIONS.items() if name==label),'cancelar')


if __name__=='__main__':
    print(choose(sys.argv[1:]))
