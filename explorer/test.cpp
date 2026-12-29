#include <cstdio>
#include "menu.cpp"
int main(){
    for(int copy:{0,1,2}){
        ComPtr<IClassFactory> f;
        if(FAILED(DllGetClassObject(copy==2?Smart:copy?Copy:Save,IID_PPV_ARGS(&f))))return 1;
        ComPtr<IExplorerCommand> c;
        if(FAILED(f->CreateInstance(nullptr,IID_PPV_ARGS(&c))))return 2;
        PWSTR title=nullptr;
        if(FAILED(c->GetTitle(nullptr,&title)))return 3;
        if(wcscmp(title,copy==2?L"Criar Markdown Inteligente":copy?L"Copiar como Markdown":L"Converter para Markdown"))return 4;
        CoTaskMemFree(title);
        EXPCMDSTATE state;
        if(FAILED(c->GetState(nullptr,FALSE,&state))||state!=ECS_HIDDEN)return 5;
    }
    return 0;
}
