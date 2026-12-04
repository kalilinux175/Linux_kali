sudo apt update
sudo apt install git python3 python3-pip python3-venv -y

sudo apt update && sudo apt install git python3 python3-pip python3-venv -y 
git clone https://github.com/kalilinux175/Phoneinfo.git 
cd Phoneinfo 
python3 -m venv .venv 
source .venv/bin/activate 
pip install -r requirements.txt 
python3 the_shadow.py
