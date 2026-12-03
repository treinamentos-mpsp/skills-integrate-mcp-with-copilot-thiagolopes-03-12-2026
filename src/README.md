# API de Atividades da Mergington High School

Uma aplicação FastAPI super simples que permite aos estudantes visualizar e se inscrever em atividades extracurriculares.

## Funcionalidades

- Visualizar todas as atividades extracurriculares disponíveis
- Cadastro de estudantes e autenticação por sessão
- Professores podem registrar e remover participantes de qualquer atividade
- Consultores podem registrar e remover participantes apenas das atividades atribuídas
- Estudantes podem visualizar atividades e participantes

## Primeiros Passos

1. Instale as dependências:

   ```
   pip install -r ../requirements.txt
   ```

2. Configure as contas da equipe e a chave de sessão. O cadastro público cria somente contas de estudante; contas de professor e consultor devem ser provisionadas pelo responsável pelo serviço.

   ```
   export SESSION_SECRET="$(openssl rand -hex 32)"
   export STAFF_USERS_JSON='[{"email":"teacher@mergington.edu","password":"replace-with-a-secret","role":"teacher"},{"email":"consultant@mergington.edu","password":"replace-with-a-secret","role":"club_consultant","activities":["Chess Club"]}]'
   ```

   `SESSION_COOKIE_SECURE=true` deve ser definido quando o app estiver servido por HTTPS. Não versione credenciais nem use as senhas de exemplo em produção.

3. Execute a aplicação a partir deste diretório:

   ```
   uvicorn app:app --reload
   ```

4. Abra seu navegador e vá para:
   - Documentação da API: http://localhost:8000/docs
   - Documentação alternativa: http://localhost:8000/redoc
   - Aplicação: http://localhost:8000/

## Endpoints da API

| Método | Endpoint                                                          | Descrição                                                           |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| POST   | `/auth/register`                                                  | Criar uma conta de estudante e iniciar sessão                       |
| POST   | `/auth/login`                                                     | Iniciar sessão                                                      |
| POST   | `/auth/logout`                                                    | Encerrar sessão                                                     |
| GET    | `/auth/me`                                                        | Obter o perfil da sessão atual                                      |
| GET    | `/activities`                                                     | Obter atividades e participantes                                    |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Registrar um estudante (professor ou consultor atribuído)           |
| DELETE | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Remover um estudante (professor ou consultor atribuído)          |

## Modelo de Dados

A aplicação usa um modelo de dados simples com identificadores significativos:

1. **Atividades** - Usa o nome da atividade como identificador:

   - Descrição
   - Cronograma
   - Número máximo de participantes permitidos
   - Lista de emails de estudantes que estão inscritos

2. **Estudantes** - Usa email como identificador:
   - Nome
   - Nível da série

Contas cadastradas e atividades continuam armazenadas na memória e são redefinidas quando o servidor reinicia. Senhas são armazenadas como hashes PBKDF2; as sessões usam cookies assinados. Configure `SESSION_SECRET` com um valor aleatório persistente em produção para manter as sessões válidas entre reinicializações.
