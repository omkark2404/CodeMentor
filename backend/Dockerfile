FROM python:3.10-slim

RUN apt-get update && apt-get install -y \
    nodejs npm \
    clang-tidy \
    default-jdk \
    r-base \
    curl \
    gnupg \
    && npm install -g eslint \
    && curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y \
    && . "$HOME/.cargo/env" && rustup component add clippy \
    && curl -L https://github.com/checkstyle/checkstyle/releases/download/checkstyle-10.3.3/checkstyle-10.3.3-all.jar -o /usr/local/lib/checkstyle-10.3.3-all.jar \
    && apt-get update && apt-get install -y dotnet-sdk-8.0 \
    && dotnet tool install -g csharpier \
    && export PATH="$PATH:$HOME/.dotnet/tools" \
    && R -e "install.packages('lintr', repos='https://cloud.r-project.org/')" \
    && apt-get clean && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]