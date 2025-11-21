"""
Sistema RAG para incluir informações do PPC do curso de Ciência da Computação da PUC Minas.
"""
import os
from typing import List, Optional
from pathlib import Path

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer

# Configurações
CHROMA_DB_PATH = "./chroma_db"
MARKDOWN_PATH = "./data/ppc-small.md"  # Arquivo Markdown
EMBEDDING_MODEL = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"  # Suporta português
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
SIMILARITY_THRESHOLD = 0.2  # Threshold mínimo para considerar chunks relevantes (reduzido)
TOP_K = 5  # Número máximo de chunks a retornar (aumentado)


class RAGSystem:
    """Sistema RAG para buscar informações do PPC quando pertinente."""
    
    def __init__(self):
        self.embedding_model = SentenceTransformer(EMBEDDING_MODEL)
        self.client = chromadb.PersistentClient(
            path=CHROMA_DB_PATH,
            settings=Settings(anonymized_telemetry=False)
        )
        self.collection = None
        self._initialize_collection()
        self._ensure_data_loaded()
    
    def _initialize_collection(self):
        """Inicializa ou carrega a coleção do ChromaDB."""
        try:
            self.collection = self.client.get_or_create_collection(
                name="ppc_documents",
                metadata={"description": "PPC do curso de Ciência da Computação PUC Minas"}
            )
        except Exception as e:
            print(f"Erro ao inicializar coleção: {e}")
            self.collection = None
    
    def _ensure_data_loaded(self):
        """Garante que o PDF foi carregado no banco de dados."""
        if self.collection is None:
            return
        
        # Verifica se já há documentos carregados
        count = self.collection.count()
        if count > 0:
            print(f"✅ Base de dados vetorial já possui {count} chunks carregados")
            return
        
        # Carrega o arquivo Markdown se ainda não foi carregado
        md_path = Path(MARKDOWN_PATH)
        if not md_path.exists():
            print(f"⚠️ Arquivo Markdown não encontrado em {MARKDOWN_PATH}")
            return
        
        print(f"📄 Carregando Markdown: {md_path}")
        self._load_markdown(md_path)
    
    def _load_markdown(self, md_path: Path):
        """Carrega e processa o arquivo Markdown, dividindo em chunks e armazenando no ChromaDB."""
        try:
            # Lê o arquivo Markdown
            with open(md_path, 'r', encoding='utf-8') as f:
                full_text = f.read()
            
            if not full_text.strip():
                print("⚠️ Arquivo Markdown está vazio")
                return
            
            print(f"📝 Arquivo Markdown carregado ({len(full_text)} caracteres)")
            
            # Divide em chunks
            chunks = self._split_text(full_text)
            print(f"📝 Markdown dividido em {len(chunks)} chunks")
            
            # Gera embeddings e armazena
            documents = []
            embeddings = []
            ids = []
            
            for i, chunk in enumerate(chunks):
                if chunk.strip():  # Ignora chunks vazios
                    documents.append(chunk)
                    embedding = self.embedding_model.encode(chunk).tolist()
                    embeddings.append(embedding)
                    # IDs mais descritivos baseados no cabeçalho
                    header = chunk.split('\n')[0] if '\n' in chunk else "chunk"
                    # Limpa o header para usar como ID
                    header_id = header.replace('#', '').strip().replace(' ', '_')[:50]
                    ids.append(f"{header_id}_{i}" if header_id else f"chunk_{i}")
            
            if documents:
                self.collection.add(
                    documents=documents,
                    embeddings=embeddings,
                    ids=ids
                )
                print(f"✅ {len(documents)} chunks armazenados no ChromaDB")
            else:
                print("⚠️ Nenhum chunk válido para armazenar")
                
        except Exception as e:
            print(f"❌ Erro ao carregar Markdown: {e}")
            import traceback
            traceback.print_exc()
    
    def _split_text(self, text: str) -> List[str]:
        """
        Divide o texto em chunks baseado em cabeçalhos Markdown (## e ###).
        Preserva a estrutura hierárquica do documento.
        Estratégia:
        - Cabeçalhos ## (nível 2) criam novos chunks principais
        - Cabeçalhos ### (nível 3) são agrupados dentro do chunk do nível 2
        - Se um chunk ficar muito grande (>CHUNK_SIZE*1.5), divide por ###
        """
        lines = text.split('\n')
        chunks = []
        current_chunk_lines = []
        current_level2_header = None
        
        for i, line in enumerate(lines):
            # Detecta cabeçalho nível 2 (## mas não ###)
            if line.startswith('##') and not line.startswith('###'):
                # Salva chunk anterior se houver
                if current_chunk_lines and current_level2_header:
                    chunk_text = '\n'.join(current_chunk_lines)
                    if chunk_text.strip():
                        chunks.append(chunk_text)
                
                # Inicia novo chunk com cabeçalho nível 2
                current_level2_header = line.strip()
                current_chunk_lines = [line]
            
            # Detecta cabeçalho nível 3 (###)
            elif line.startswith('###'):
                # Se o chunk atual está muito grande, salva e inicia novo
                if current_chunk_lines:
                    current_text = '\n'.join(current_chunk_lines)
                    word_count = len(current_text.split())
                    
                    if word_count > CHUNK_SIZE * 1.5:
                        # Chunk muito grande - salva o atual
                        if current_text.strip():
                            chunks.append(current_text)
                        # Inicia novo chunk com este cabeçalho nível 3
                        current_chunk_lines = [current_level2_header, line] if current_level2_header else [line]
                    else:
                        # Continua no mesmo chunk
                        current_chunk_lines.append(line)
                else:
                    # Primeiro conteúdo do chunk
                    if current_level2_header:
                        current_chunk_lines = [current_level2_header, line]
                    else:
                        current_chunk_lines = [line]
            
            else:
                # Linha normal - adiciona ao chunk atual
                if not current_chunk_lines:
                    # Se não há chunk iniciado, cria um com header padrão
                    current_level2_header = "## Documento"
                    current_chunk_lines = [current_level2_header]
                current_chunk_lines.append(line)
        
        # Adiciona o último chunk
        if current_chunk_lines:
            chunk_text = '\n'.join(current_chunk_lines)
            if chunk_text.strip():
                chunks.append(chunk_text)
        
        # Se não encontrou cabeçalhos, usa divisão por palavras como fallback
        if not chunks or len(chunks) == 1 and not any('##' in c for c in chunks):
            print("⚠️ Nenhum cabeçalho Markdown encontrado, usando divisão por palavras")
            words = text.split()
            for i in range(0, len(words), CHUNK_SIZE - CHUNK_OVERLAP):
                chunk_words = words[i:i + CHUNK_SIZE]
                chunk = " ".join(chunk_words)
                chunks.append(chunk)
        
        print(f"📑 Documento dividido em {len(chunks)} chunks baseados em cabeçalhos")
        return chunks
    
    def retrieve_relevant_context(self, query: str) -> Optional[str]:
        """
        Busca contexto relevante do PPC baseado na query.
        Retorna None se não encontrar chunks relevantes.
        """
        if self.collection is None:
            print("⚠️ Coleção não inicializada")
            return None
        
        count = self.collection.count()
        if count == 0:
            print("⚠️ Coleção vazia - nenhum documento carregado")
            return None
        
        print(f"🔍 Buscando contexto para: '{query}' (coleção tem {count} chunks)")
        
        try:
            # Gera embedding da query
            query_embedding = self.embedding_model.encode(query).tolist()
            
            # Busca chunks similares
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=TOP_K
            )
            
            print(f"📊 Resultados da busca: {len(results.get('documents', [[]])[0])} documentos encontrados")
            
            if not results.get('documents') or not results['documents'][0]:
                print("⚠️ Nenhum documento retornado pela busca")
                return None
            
            # Filtra por relevância (usando distâncias se disponíveis)
            relevant_chunks = []
            documents = results['documents'][0]
            distances = results.get('distances', [[]])[0] if 'distances' in results else []
            
            print(f"📏 Distâncias recebidas: {distances}")
            
            for i, doc in enumerate(documents):
                # Se temos distâncias, filtra por threshold
                # ChromaDB usa distância, então valores menores = mais similares
                if distances and len(distances) > i:
                    distance = distances[i]
                    # Para embeddings normalizados, distância típica é 0-2
                    # Similaridade = 1 - (distância / 2)
                    similarity = 1 - (distance / 2) if distance <= 2 else max(0, 1 - distance)
                    print(f"  Chunk {i}: distância={distance:.3f}, similaridade={similarity:.3f}, threshold={SIMILARITY_THRESHOLD}")
                    
                    if similarity < SIMILARITY_THRESHOLD:
                        print(f"    ❌ Rejeitado (similaridade muito baixa)")
                        continue
                else:
                    # Se não temos distâncias, aceita todos os resultados
                    print(f"  Chunk {i}: aceito (sem distância disponível)")
                
                relevant_chunks.append(doc)
            
            if not relevant_chunks:
                print(f"⚠️ Nenhum chunk passou no filtro de similaridade (threshold={SIMILARITY_THRESHOLD})")
                # Se nenhum passou no filtro mas temos documentos, retorna os top 2 mesmo assim
                if documents:
                    print(f"🔄 Retornando top 2 chunks mesmo com baixa similaridade")
                    relevant_chunks = documents[:2]
            
            if not relevant_chunks:
                return None
            
            # Combina chunks relevantes
            context = "\n\n".join(relevant_chunks)
            print(f"✅ Retornando {len(relevant_chunks)} chunks relevantes")
            return context
            
        except Exception as e:
            print(f"❌ Erro ao buscar contexto: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def should_use_rag(self, query: str) -> bool:
        """
        Determina se a query é relevante para o PPC.
        Retorna True se a query parece ser sobre o curso, PUC Minas, etc.
        """
        query_lower = query.lower()
        
        # Palavras-chave que indicam relevância para o PPC
        keywords = [
            "puc", "minas", "curso", "ciência da computação", "computação",
            "graduação", "disciplina", "matéria", "professor", "nota",
            "crédito", "horas", "período", "semestre", "grade", "curricular",
            "bacharelado", "trabalho de conclusão", "tcc", "estágio",
            "projeto pedagógico", "ppc", "objetivo", "competência"
        ]
        
        return any(keyword in query_lower for keyword in keywords)


# Instância global do sistema RAG
_rag_system: Optional[RAGSystem] = None


def get_rag_system() -> Optional[RAGSystem]:
    """Retorna a instância global do sistema RAG."""
    global _rag_system
    if _rag_system is None:
        try:
            _rag_system = RAGSystem()
        except Exception as e:
            print(f"❌ Erro ao inicializar sistema RAG: {e}")
            return None
    return _rag_system

