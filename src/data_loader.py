import requests
import pandas as pd
import urllib3
from bs4 import BeautifulSoup
from datetime import date

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_b3_curve(ref_date=None):
    """
    Fetch the DI interest rate curve from B3 (Brazil's stock exchange).
    
    Parameters
    ----------
    ref_date : datetime.date, optional
        Reference date for the curve. Defaults to today's date.
        
    Returns
    -------
    pd.DataFrame
        DataFrame with maturity (days) as index and 'rate_252' column
        containing annualized interest rates.
    """
    if ref_date is None:
        ref_date = date.today()
    
    date_bar = ref_date.strftime("%d/%m/%Y")
    date_tog = ref_date.strftime("%Y%m%d")

    url = f'https://www2.bmf.com.br/pages/portal/bmfbovespa/boletim1/TxRef1.asp?Data={date_bar}&Data1={date_tog}&slcTaxa=PRE'
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/75.0.3770.100 Safari/537.36"
    }

    response = requests.get(url, headers=headers, verify=False)
    soup = BeautifulSoup(response.content, 'html.parser')
    text = soup.find_all('td')

    days = []
    rate252_business_days = []

    for i in range(0, len(text), 3):
        try:
            if 'tabelaConteudo' in str(text[i].get('class')):
                day = int(text[i].text.replace('\\r\\n', '').strip())
                rate = float(text[i+1].text.replace('\\r\\n', '').replace(',', '.').strip()) / 100
                days.append(day)
                rate252_business_days.append(rate)
        except:
            pass

    return pd.DataFrame({'rate_252': rate252_business_days}, index=days)

def get_copom_history(date_filter='2020-01-01'):
    """
    Fetch historical COPOM (Central Bank) interest rate decisions.
    
    Parameters
    ----------
    date_filter : str, optional
        Minimum date to retrieve (YYYY-MM-DD format). Default: '2020-01-01'
        
    Returns
    -------
    pd.DataFrame
        DataFrame with COPOM meetings and decisions, including
        'DataReuniaoCopom', 'MetaSelic', and 'Decisão (bps)' columns.
    """
    url = "https://www.bcb.gov.br/api/servico/sitebcb/historicotaxasjuros"
    response = requests.get(url)
    j = response.json()

    tbl_copom = pd.json_normalize(j['conteudo'])
    tbl_copom['DataReuniaoCopom'] = pd.to_datetime(tbl_copom['DataReuniaoCopom']).values.astype('datetime64[D]')
    
    tbl_copom['Decisão (bps)'] = (tbl_copom['MetaSelic'] - tbl_copom['MetaSelic'].shift(-1)) * 100.
    
    return tbl_copom[tbl_copom['DataReuniaoCopom'] >= date_filter].copy()