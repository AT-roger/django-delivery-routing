# Django Delivery Routing

Protótipo de painel de entregas com autenticação Django e um mapa interativo de Fortaleza, gerado com Folium. O mapa inclui pontos demonstrativos, minimapa e controle de localização do navegador.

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
