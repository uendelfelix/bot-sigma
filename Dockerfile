# 1. Puxa uma máquina blindada já com o navegador da Microsoft de fábrica
FROM mcr.microsoft.com/playwright/python:v1.41.0-jammy

# 2. Cria a nossa pasta de trabalho lá dentro
WORKDIR /app

# 3. Copia nossos arquivos para dentro da blindagem
COPY . /app

# 4. Instala as peças do motor
RUN pip install -r requirements.txt

# 5. Prepara a porta de energia
ENV PORT=10000
EXPOSE $PORT

# 6. Dá a partida no servidor
CMD gunicorn --bind 0.0.0.0:$PORT servidor:app