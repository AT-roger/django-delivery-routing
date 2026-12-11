# Django Delivery Routing

Protótipo de painel de entregas com autenticação Django e um mapa interativo de Fortaleza, gerado com Folium. O mapa inclui pontos demonstrativos, minimapa e controle de localização do navegador.

## Notebook de roteirização

**O método principal combina vizinho mais próximo com múltiplos pontos de partida e refinamento 2-opt.** O [notebook](notebooks/LassaUpdateAPIDB.ipynb) testa todos os pontos como início nas células que gravam as rotas. Para cada ponto de partida, o vizinho mais próximo monta a primeira sequência de paradas. O 2-opt tenta encurtá-la invertendo trechos, e a função guarda a rota de menor custo encontrada. Esse procedimento é usado para ordenar os destinos e, depois de separá-los conforme a capacidade dos veículos, para gerar a rota de cada grupo.

O notebook também contém experimentos separados com agrupamento hierárquico por ligação completa, K-means seguido de vizinho mais próximo e uma formulação do Problema de Roteirização de Veículos Capacitado (CVRP) no Gurobi. O painel Django público exibe um mapa com marcadores demonstrativos. O cálculo de rotas fica no notebook.

O custo usa as coordenadas dos pontos, sem consulta à malha viária. Na versão arquivada, a fórmula de distância do vizinho mais próximo subtrai componentes do mesmo ponto e a função de custo do 2-opt conta o trecho de retorno duas vezes. As rotas do notebook são resultados experimentais.

A versão original está no [Google Colab](https://colab.research.google.com/drive/1w0VfhTtjRizlPUfEVmGWfPVsABMDUkbs).

As células que carregam o GeoJSON dos bairros e o CSV de entregas usam caminhos do Google Drive. As células que gravam entregas e rotas esperam o esquema SQLite do trabalho original. Execute esses experimentos em um diretório separado, com uma cópia descartável do banco e seus próprios arquivos de entrada. O notebook está versionado sem as saídas salvas das células.

## Executar localmente

Use Python 3.10 ou superior. Crie e ative um ambiente virtual, depois instale as dependências.

```sh
python -m venv .venv
```

No Linux ou macOS:

```sh
source .venv/bin/activate
python -m pip install -r requirements.txt
export DJANGO_SECRET_KEY="$(python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())')"
export DJANGO_DEBUG=1
```

No PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:DJANGO_SECRET_KEY = python -c 'from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())'
$env:DJANGO_DEBUG = '1'
```

Crie o banco SQLite local, cadastre uma conta e inicie o servidor.

```sh
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Acesse [localhost:8000](http://localhost:8000/) e entre com a conta criada. Os blocos do mapa são carregados do OpenStreetMap.
