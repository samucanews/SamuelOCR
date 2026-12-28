#include <windows.h>
int WINAPI wWinMain(HINSTANCE,HINSTANCE,PWSTR,int){
    MessageBoxW(nullptr,L"Selecione um arquivo no Explorador e clique com o botao direito.",L"Samuel OCR",MB_OK);
    return 0;
}
