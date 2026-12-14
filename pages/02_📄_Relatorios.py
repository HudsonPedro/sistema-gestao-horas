# Primeira linha: títulos
            ws.merge_range(f'A{row}:C{row}', consultor, f_sign)
            ws.merge_range(f'F{row}:H{row}', solicitante, f_sign)
            row += 1
            
            # Segunda linha: valores
            ws.merge_range(f'A{row}:C{row}', "CRTI", f_center)
            ws.merge_range(f'F{row}:H{row}', cliente, f_center)
            row += 1
            
            # Terceira linha: relatório
            ws.merge_range(f'A{row}:C{row}', f"RELATÓRIO DE ATENDIMENTO Nº {ra_str}", f_center)
            ws.merge_range(f'F{row}:H{row}', f"RELATÓRIO DE ATENDIMENTO Nº {ra_str}", f_center)
            row += 1

            
            ws.hide_gridlines(2)
            wb.close()
            arquivos_saida.append(file_xlsx)

        resumo_status.success(f"✅ Feito! Foram gerados {len(arquivos_saida)} arquivos da aba '{aba_selecionada}'.")
        nome_zip = f"Relatorios_{aba_selecionada.replace(' ', '_')}"
        caminho_zip = f"{nome_zip}.zip"
        shutil.make_archive(nome_zip, 'zip', PASTA_SAIDA)

        st.markdown("### Download dos Arquivos")
        with open(caminho_zip, "rb") as f_zip:
            st.download_button(label="📦 BAIXAR TODOS OS RELATÓRIOS (ZIP)", data=f_zip, file_name=caminho_zip, mime="application/zip", type="primary", use_container_width=True)
            
        with st.expander("Ver arquivos individualmente..."):
            cols_dw = st.columns(3)
            for i, path in enumerate(arquivos_saida):
                nome_arq = os.path.basename(path)
                file_ext = "📄 PDF" if ".pdf" in nome_arq.lower() else "📊 Excel"
                with open(path, "rb") as file:
                    cols_dw[i % 3].download_button(label=f"Baixar {file_ext}: {nome_arq[:15]}...", data=file, file_name=nome_arq, key=path)

if st.session_state.relatorios_gerados:
    arquivos_pasta = glob.glob(os.path.join(PASTA_SAIDA, "*.*"))
    arquivos_exibicao = [f for f in arquivos_pasta if f.endswith(".pdf") or f.endswith(".xlsx")]
    if arquivos_exibicao:
        st.subheader("📥 Baixar Relatórios Gerados")
        cols_dw = st.columns(3)
        for i, path in enumerate(arquivos_exibicao):
            nome_arq = os.path.basename(path)
            file_ext = "📄 PDF" if ".pdf" in nome_arq.lower() else "📊 Excel"
            with open(path, "rb") as file:
                cols_dw[i % 3].download_button(label=f"Baixar {file_ext}: {nome_arq[:15]}...", data=file, file_name=nome_arq, key=f"btn_{path}")

@st.dialog("📩 Confirmação de Disparo em Lote")
def confirmar_envio_atendimentos_popup(arquivos_validos):
    agrupados_por_ra = {}
    for arq in arquivos_validos:
        base = arq.replace(".pdf", "").replace(".xlsx", "")
        if base not in agrupados_por_ra:
            agrupados_por_ra[base] = []
        agrupados_por_ra[base].append(arq)
    total_envios = len(agrupados_por_ra)
    st.write("Você tem certeza que deseja disparar os relatórios de atendimento em lote?")
    st.write(f"• Destinatário Cadastrado: {email_destinatario}")
    st.write(f"• Total de e-mails a serem gerados: {total_envios} mensagens")
    st.markdown("---")
    col_p1, col_p2 = st.columns(2)
    with col_p1:
        if st.button("✅ Sim, Disparar Todos", use_container_width=True):
            import time
            st.subheader("🚀 Iniciando disparo...")
            sucessos = 0
            barra = st.progress(0)
            for i, (base, lista_anexos) in enumerate(agrupados_por_ra.items()):
                sucesso, msg = enviar_relatorio_email(lista_anexos, "smtp.gmail.com", 587, "hudson.valente@crti.com.br", senha_app, email_destinatario)
                if sucesso:
                    sucessos += 1
                    st.success(msg)
                else:
                    st.error(msg)
                barra.progress((i + 1) / total_envios)
            st.info(f"📊 {sucessos} de {total_envios} e-mails enviados.")
            if sucessos == total_envios:
                st.balloons()
                time.sleep(10)
            else:
                time.sleep(5)
            st.rerun()
    with col_p2:
        if st.button("❌ Não, Cancelar", use_container_width=True):
            st.rerun()

if btn_enviar_emails:
    st.markdown("---")
    arquivos_pasta = glob.glob(os.path.join(PASTA_SAIDA, "*.*"))
    arquivos_validos = [f for f in arquivos_pasta if f.endswith(".pdf") or f.endswith(".xlsx")]
    if not arquivos_validos:
        st.warning("⚠️ Gere os relatórios primeiro.")
        st.stop()
    confirmar_envio_atendimentos_popup(arquivos_validos)
