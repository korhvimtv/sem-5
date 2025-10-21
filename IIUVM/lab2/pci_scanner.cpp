#include <iostream>
#include <fstream>
#include <string>
#include <vector>
#include <sstream>

using namespace std;

vector<string> split_and_clean(const string& line) {
    vector<string> tokens;
    stringstream ss(line);
    string token;

    while (ss >> token) {
        string cleaned_token;
        for (char c : token) {
            if (c != '|') {
                cleaned_token += c;
            }
        }
        if (!cleaned_token.empty() && cleaned_token != "+-----+------+------+----------+----------+------------------------+") {
            tokens.push_back(cleaned_token);
        }
    }
    return tokens;
}

int main() {
    const string file_path = "C:\\winxp\\pci_list.txt"; 
    ifstream file(file_path);

    if (!file.is_open()) {
        cerr << "Error: Could not open file " << file_path << endl;
        return 1;
    }

    string line;
    bool in_data_section = false;

    while (getline(file, line)) {
        if (line.empty() || line.find_first_not_of(" \t\r\n") == string::npos) {
            continue;
        }

        if (line.find("+-----+") != string::npos || line.find("Bus | Dev | Func") != string::npos) {
            if (line.find("Bus | Dev") != string::npos) {
                in_data_section = true;
            }
            continue;
        }

        vector<string> tokens = split_and_clean(line);

        if (tokens.size() >= 6) {
            cout << tokens[0] << " " << tokens[1] << " " << tokens[2] << " " 
                 << tokens[3] << " " << tokens[4] << " " << tokens[5] << endl;
        }
    }

    file.close();
    return 0;
}