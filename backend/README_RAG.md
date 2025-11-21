# Sistema RAG - Informações do PPC

O sistema RAG (Retrieval-Augmented Generation) foi implementado para incluir informações do Projeto Pedagógico do Curso (PPC) de Ciência da Computação da PUC Minas nas respostas do robô.

## Como Funciona

1. **Carregamento do PDF**: O arquivo `data/PPC-small.pdf` é automaticamente carregado e processado na primeira inicialização
2. **Divisão em Chunks**: O PDF é dividido em pedaços menores (chunks) de aproximadamente 1000 palavras
3. **Armazenamento Vetorial**: Os chunks são convertidos em embeddings e armazenados no ChromaDB
4. **Busca Inteligente**: Quando uma pergunta é feita, o sistema:
   - Verifica se a pergunta é relevante para o curso/PUC Minas
   - Busca chunks similares no banco de dados vetorial
   - Inclui apenas chunks com similaridade acima do threshold (0.3)
   - Se não encontrar chunks relevantes, ignora e usa conhecimento geral

## Configuração

O sistema RAG é inicializado automaticamente quando o servidor inicia. O banco de dados vetorial é criado em `./chroma_db/` e persiste entre execuções.

## Comportamento

- **Perguntas sobre o curso**: Se a pergunta mencionar PUC, Minas, curso, disciplinas, etc., o sistema busca informações do PPC
- **Perguntas gerais**: Para outras perguntas, o robô usa seu conhecimento prévio normalmente
- **Sem contexto relevante**: Se a busca não encontrar chunks relevantes, o sistema ignora e responde normalmente

## Dependências

- `chromadb`: Banco de dados vetorial
- `pypdf`: Leitura de PDFs
- `sentence-transformers`: Geração de embeddings (modelo multilíngue que suporta português)

## Primeira Execução

Na primeira vez que o servidor é executado, o PDF será processado e os chunks serão armazenados. Isso pode levar alguns segundos. Nas próximas execuções, o banco já estará pronto.

