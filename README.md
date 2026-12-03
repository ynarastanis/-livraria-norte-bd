# Livraria Norte

Laboratório de Banco de Dados II. Uma rede fictícia de livrarias, com os três trabalhos da disciplina no mesmo sistema.

O banco é SQLite. Não precisa instalar servidor: o aplicativo cria os dois arquivos na primeira execução.

- `dados/producao.db` — operação, triggers, views de carga e a comparação entre os bancos
- `dados/homologacao.db` — dimensões, fato e, num script separado, as views da área de dados

O script entregável da modelagem continua só com dimensões e fatos. As views analíticas vão para o mesmo arquivo de banco porque, no SQLite, uma view precisa estar no banco das tabelas que lê. A comparação entre produção e homologação é a view `vw_qualidade_entre_bancos`: a carga grava uma fotografia das contagens e a view confronta a produção atual com essa fotografia.

## Os três trabalhos

1. **Produção e homologação.** Dois bancos. O arquivo para entregar da modelagem é somente [sql/homologacao/dimensoes_e_fatos.sql](sql/homologacao/dimensoes_e_fatos.sql). A homologação é alimentada pelas views `vw_carga_*`, com `INSERT … SELECT` em [sql/carga/carregar_homologacao.sql](sql/carga/carregar_homologacao.sql).
2. **CRUD e pesquisa.** Dá para incluir, editar e excluir as tabelas operacionais, montar um relatório escolhendo tabela e campos, e exportar CSV ou Excel.
3. **Área de dados.** O painel lê views: vendas, margem, Pareto (curva ABC) e qualidade da carga, inclusive a comparação entre os dois bancos.

## Assuntos da disciplina

O mínimo pedido é dois assuntos, um deles views. Aqui:

- **Views**, que alimentam a homologação e servem o painel.
- **Triggers**, que auditam alterações, recalculam o total do pedido, impedem excluir pedido faturado e versionam o cliente quando a cidade muda.

`dim_cliente` é SCD tipo 2. O fato aponta para a versão do cliente que valia na data da venda. O grão de `fato_venda` é o item de pedido faturado.

## Como rodar

No Windows, dê dois cliques em `iniciar.bat`. Ou, na pasta do projeto:

```bash
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

Abra http://127.0.0.1:5050

Para recriar a demonstração, use o botão na página inicial. Para repetir só a carga da homologação, use o botão em Homologação ou na Área de dados.

Os testes das regras ficam em `testes/testar_regras.py`.

## O que mostrar

1. O script das dimensões e fatos. Ele cria só tabelas e índices. As views analíticas entram depois, no mesmo arquivo de banco.
2. Uma view `vw_carga_*` e o botão que faz a carga.
3. Os quatro efeitos dos triggers, no CRUD e na auditoria.
4. Um relatório exportado.
5. A curva de Pareto e a view que compara os dois bancos.
