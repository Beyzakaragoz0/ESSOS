#include <iostream>
#include <fstream>
#include <string>
#include <map>
#include <vector>
#include <sstream>
#include <algorithm>

using namespace std;

map<string, int> bellek_sayi;
map<string, string> bellek_metin;
map<string, vector<int>> bellek_dizi;
map<string, vector<string>> bellek_fonksiyon;

// --- Hata Ayıklama Sistemi ---
void hataVer(string mesaj, string detay = "") {
    cout << "\n[🔱 ESSOS HATASI]: " << mesaj;
    if (!detay.empty()) cout << " -> (" << detay << ")";
    cout << "\n-----------------------------------" << endl;
}

string temizle(string s) {
    if (s.empty()) return "";
    size_t ilk = s.find_first_not_of(" \t\r\n");
    if (string::npos == ilk) return "";
    size_t son = s.find_last_not_of(" \t\r\n");
    return s.substr(ilk, (son - ilk + 1));
}

vector<string> parcalaraAyir(string s) {
    vector<string> sonuclar;
    stringstream ss(s); string parca;
    while (ss >> parca) sonuclar.push_back(parca);
    return sonuclar;
}

int degerCoz(string ifade, int satir) {
    ifade = temizle(ifade);
    if (ifade == "dogru") return 1; if (ifade == "yanlis") return 0;
    
    if (ifade.find("boyut_") == 0) {
        string dAd = ifade.substr(6);
        return bellek_dizi.count(dAd) ? (int)bellek_dizi[dAd].size() : 0;
    }
    
    if (ifade.find("[") != string::npos) {
        string dAd = ifade.substr(0, ifade.find("[")), icerik = ifade.substr(ifade.find("[") + 1);
        icerik = temizle(icerik.substr(0, icerik.find("]")));
        int idx = (!icerik.empty() && isdigit(icerik[0])) ? stoi(icerik) : (bellek_sayi.count(icerik) ? bellek_sayi[icerik] : 0);
        return (bellek_dizi.count(dAd) && idx >= 0 && idx < (int)bellek_dizi[dAd].size()) ? bellek_dizi[dAd][idx] : 0;
    }
    
    if (!ifade.empty() && (isdigit(ifade[0]) || (ifade[0] == '-' && ifade.size() > 1))) return stoi(ifade);
    
    if (bellek_sayi.count(ifade)) return bellek_sayi[ifade];
    
    if (!ifade.empty() && !isdigit(ifade[0]) && ifade[0] != '-' && ifade != "{" && ifade != "}") {
        hataVer("Tanimlanmamis degisken kullanildi", ifade);
    }
    return 0;
}

void evrenselCalistir(vector<string> satirlar) {
    int imlec = 0, emniyet = 0;
    while (imlec < (int)satirlar.size() && emniyet++ < 10000) {
        string satirStr = temizle(satirlar[imlec]);
        if (satirStr.empty() || satirStr.find("Valar_morghulis") == 0 || satirStr == "{") { imlec++; continue; }
        vector<string> p = parcalaraAyir(satirStr); string k = p[0];

        if (k == "tam_sayi" || k == "mantik" || bellek_sayi.count(k)) {
            bool yeni = (k == "tam_sayi" || k == "mantik");
            string vAd = yeni ? p[1] : k; int bIdx = yeni ? 3 : 2;
            int sonuc = degerCoz(p[bIdx], imlec);
            if ((int)p.size() > bIdx + 2) {
                string op = p[bIdx+1]; int v2 = degerCoz(p[bIdx+2], imlec);
                if (op == "+") sonuc += v2; 
                else if (op == "-") sonuc -= v2;
                else if (op == "*") sonuc *= v2; 
                else if (op == "/") {
                    if (v2 == 0) hataVer("Sifira bolme hatasi!", "Payda 0 olamaz");
                    else sonuc /= v2;
                }
                else if (op == "%") {
                    if (v2 == 0) hataVer("Mod alma hatasi!", "0 ile mod alinamaz");
                    else sonuc %= v2;
                }
            }
            bellek_sayi[vAd] = sonuc;
        }
        else if (k == "dizi") {
            string dAd = p[1]; vector<int> v; bool b = false;
            for (auto& s : p) { if (s == "[") b = true; else if (s == "]") break; else if (b) v.push_back(stoi(s)); }
            bellek_dizi[dAd] = v;
        }
        else if (k == "cikti_ver") {
            if (satirStr.find("\"") != string::npos) {
                size_t p1 = satirStr.find("\""), p2 = satirStr.find_last_of("\"");
                cout << ">> " << satirStr.substr(p1 + 1, p2 - p1 - 1) << endl;
            } else cout << ">> " << degerCoz(p[1], imlec) << endl;
        }
        else if (k == "girdi_al") {
            int deger;
            cout << ">> Giris Yapin: ";
            cin >> deger;
            bellek_sayi[p[1]] = deger;
        }
        else if (k == "gece_nobeti" || k == "eger") {
            int v1 = degerCoz(p[1], imlec), v2 = degerCoz(p[3], imlec);
            bool d = (p[2] == "==") ? (v1 == v2) : (p[2] == ">") ? (v1 > v2) : (v1 < v2);
            if (!d) {
                int s = 0;
                while (++imlec < (int)satirlar.size()) {
                    string s_temp = temizle(satirlar[imlec]);
                    if (s_temp.find("{") != string::npos) s++;
                    if (s_temp.find("}") != string::npos) { if (s <= 1) break; s--; }
                }
                // Eger sart saglanmadiysa ve hemen sonra 'degilse' varsa, degilse satırına git
                if (imlec + 1 < (int)satirlar.size() && temizle(satirlar[imlec+1]).find("degilse") == 0) {
                    imlec++; // Değilse satırını işlemesi için imleci kaydır
                }
            }
        }
        else if (k == "degilse") {
            // Buraya gelindiyse 'eger' blogu zaten calisti demektir, o yuzden blogu atla
            int s = 0;
            while (++imlec < (int)satirlar.size()) {
                string s_temp = temizle(satirlar[imlec]);
                if (s_temp.find("{") != string::npos) s++;
                if (s_temp.find("}") != string::npos) { if (s <= 1) break; s--; }
            }
        }
        else if (k == "gorevi_yap") {
            if (bellek_fonksiyon.count(p[1])) evrenselCalistir(bellek_fonksiyon[p[1]]);
            else hataVer("Fonksiyon bulunamadi", p[1]);
        }
        else if (satirStr.find("}") != string::npos) {
            int a = imlec, s = 0;
            while (--a >= 0) {
                if (satirlar[a].find("}") != string::npos) s++;
                if (satirlar[a].find("gece_nobeti") != string::npos) { if (s == 0) { imlec = a - 1; break; } s--; }
                if (satirlar[a].find("eger") != string::npos) { if (s == 0) break; s--; }
            }
        }
        else if (k == "tahti_devret") break;
        imlec++;
    }
}

int main() {
    ifstream d("deneme.tr"); vector<string> tum, ana; string s;
    if (!d.is_open()) return 1;
    while (getline(d, s)) { if(!s.empty() && s.back() == '\r') s.pop_back(); tum.push_back(s); }
    d.close();
    cout << "--- Essos V7.0 (Platinum Edition) ---" << endl;
    for (int i = 0; i < (int)tum.size(); i++) {
        vector<string> p = parcalaraAyir(tum[i]);
        if (p.empty()) continue;
        if (p[0] == "gorev_baslat") {
            string fAd = p[1]; vector<string> fKod; int par = 0;
            while (++i < (int)tum.size()) {
                fKod.push_back(tum[i]);
                if (tum[i].find("{") != string::npos) par++;
                if (tum[i].find("}") != string::npos) { if (par <= 1) break; par--; }
            }
            bellek_fonksiyon[fAd] = fKod;
        } else ana.push_back(tum[i]);
    }
    evrenselCalistir(ana); return 0;
}