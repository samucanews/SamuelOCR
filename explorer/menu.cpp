#define UNICODE
#define _UNICODE
#include <windows.h>
#include <shlobj.h>
#include <shlwapi.h>
#include <wrl.h>
#include <string>
#include <memory>
using namespace Microsoft::WRL;
constexpr GUID Save={0x8e212015,0x3f16,0x488f,{0x8e,0x7d,0xe3,0x65,0x99,0x0e,0xed,0xc1}};
constexpr GUID Copy={0x42f87a71,0x407d,0x4b31,{0x91,0x0e,0x9e,0x22,0x81,0x57,0xb2,0xfe}};
constexpr GUID Smart={0x7b7d3704,0x945a,0x4262,{0xbc,0x10,0xca,0x62,0x81,0xe6,0x01,0x52}};
using Owned=std::unique_ptr<wchar_t,decltype(&CoTaskMemFree)>;
static HRESULT selected(IShellItemArray* items,PWSTR* path,DWORD index=0){
    DWORD n=0;
    if(!items || FAILED(items->GetCount(&n)) || index>=n) return E_INVALIDARG;
    ComPtr<IShellItem> item;
    HRESULT hr=items->GetItemAt(index,&item);
    if(FAILED(hr))return hr;
    SFGAOF attr=0;
    if(FAILED(item->GetAttributes(SFGAO_FOLDER|SFGAO_FILESYSTEM,&attr)) ||
       (attr&(SFGAO_FOLDER|SFGAO_FILESYSTEM))!=SFGAO_FILESYSTEM)return E_INVALIDARG;
    return item->GetDisplayName(SIGDN_FILESYSPATH,path);
}
struct Command: RuntimeClass<RuntimeClassFlags<ClassicCom>,IExplorerCommand>{
    int copy;
    explicit Command(int mode):copy(mode){}
    IFACEMETHODIMP GetTitle(IShellItemArray*,PWSTR* out) override{
        return SHStrDupW(copy==2?L"Criar Markdown Inteligente":copy?L"Copiar como Markdown":L"Converter para Markdown",out);
    }
    IFACEMETHODIMP GetIcon(IShellItemArray*,PWSTR* out) override{*out=nullptr;return E_NOTIMPL;}
    IFACEMETHODIMP GetToolTip(IShellItemArray*,PWSTR* out) override{*out=nullptr;return E_NOTIMPL;}
    IFACEMETHODIMP GetCanonicalName(GUID* id) override{*id=copy==2?Smart:copy?Copy:Save;return S_OK;}
    IFACEMETHODIMP GetState(IShellItemArray* items,BOOL,EXPCMDSTATE* state) override{
        PWSTR p=nullptr;
        *state=SUCCEEDED(selected(items,&p))?ECS_ENABLED:ECS_HIDDEN;
        CoTaskMemFree(p);return S_OK;
    }
    IFACEMETHODIMP Invoke(IShellItemArray* items,IBindCtx*) override try{
        PWSTR p=nullptr;
        HRESULT hr=selected(items,&p);
        if(FAILED(hr))return hr;
        Owned file(p,CoTaskMemFree);
        if(wcschr(p,L'"'))return E_INVALIDARG;
        PWSTR dir=nullptr;
        hr=SHGetKnownFolderPath(FOLDERID_LocalAppData,static_cast<DWORD>(KF_FLAG_NO_PACKAGE_REDIRECTION),nullptr,&dir);
        if(FAILED(hr))return hr;
        Owned owner(dir,CoTaskMemFree);
        std::wstring root=std::wstring(dir)+LR"(\SamuelOCR\alpha1)";
        std::wstring exe=root+LR"(\env\Scripts\pythonw.exe)";
        std::wstring cmd=L"\""+exe+L"\" \""+root+L"\\launch.py\" "+(copy==2?L"smart":copy?L"copy":L"save")+L" \""+file.get()+L"\"";
        DWORD count=0;
        if(FAILED(items->GetCount(&count)))return E_INVALIDARG;
        for(DWORD index=1;index<count;++index){
            PWSTR next=nullptr;
            hr=selected(items,&next,index);
            if(FAILED(hr))return hr;
            Owned path(next,CoTaskMemFree);
            if(wcschr(next,L'"'))return E_INVALIDARG;
            cmd+=L" \"";cmd+=next;cmd+=L"\"";
        }
        if(cmd.size()>=32767)return HRESULT_FROM_WIN32(ERROR_FILENAME_EXCED_RANGE);
        STARTUPINFOW si{};si.cb=sizeof(si); PROCESS_INFORMATION pi{};
        if(!CreateProcessW(exe.c_str(),cmd.data(),nullptr,nullptr,FALSE,0,nullptr,root.c_str(),&si,&pi))
            return HRESULT_FROM_WIN32(GetLastError());
        CloseHandle(pi.hThread);CloseHandle(pi.hProcess);return S_OK;
    }catch(...){return E_FAIL;}
    IFACEMETHODIMP GetFlags(EXPCMDFLAGS* f) override{*f=ECF_DEFAULT;return S_OK;}
    IFACEMETHODIMP EnumSubCommands(IEnumExplorerCommand** e) override{*e=nullptr;return E_NOTIMPL;}
};
struct Factory: RuntimeClass<RuntimeClassFlags<ClassicCom>,IClassFactory>{
    int copy;
    explicit Factory(int mode):copy(mode){}
    IFACEMETHODIMP CreateInstance(IUnknown* outer,REFIID iid,void** out) override{
        *out=nullptr;if(outer)return CLASS_E_NOAGGREGATION;
        auto c=Make<Command>(copy);return c.Get()?c.CopyTo(iid,out):E_OUTOFMEMORY;
    }
    IFACEMETHODIMP LockServer(BOOL) override{return S_OK;}
};
STDAPI DllGetClassObject(REFCLSID id,REFIID iid,void** out){
    *out=nullptr;if(id!=Save && id!=Copy && id!=Smart)return CLASS_E_CLASSNOTAVAILABLE;
    auto f=Make<Factory>(id==Smart?2:id==Copy?1:0);return f.Get()?f.CopyTo(iid,out):E_OUTOFMEMORY;
}
STDAPI DllCanUnloadNow(){return S_FALSE;}
