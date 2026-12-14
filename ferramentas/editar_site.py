import re, pathlib
p = pathlib.Path("C:/Users/meyer/NeuroFoco/site/index.html"); s = p.read_text(encoding="utf-8")

# padrão de quebra-cabeça + símbolo da fita (laço de conscientização)
s = re.sub(r'<pattern id="pecas".*?</pattern>', '''<pattern id="pecas" width="40" height="40" patternUnits="userSpaceOnUse" patternTransform="rotate(-20)">
      <rect width="20" height="20" fill="#EF4444"/><rect x="20" width="20" height="20" fill="#2563EB"/>
      <rect y="20" width="20" height="20" fill="#FACC15"/><rect x="20" y="20" width="20" height="20" fill="#0EA5E9"/>
      <circle cx="20" cy="10" r="4.5" fill="#EF4444"/><circle cx="10" cy="20" r="4.5" fill="#FACC15"/>
      <circle cx="30" cy="20" r="4.5" fill="#2563EB"/><circle cx="20" cy="30" r="4.5" fill="#0EA5E9"/>
      <path d="M0 0H40V40H0z M20 0v5.5M20 14.5V25.5M20 34.5V40M0 20h5.5M14.5 20h11M34.5 20H40" fill="none" stroke="#1B1F4A" stroke-width="1.1"/>
      <circle cx="20" cy="10" r="4.5" fill="none" stroke="#1B1F4A" stroke-width="1.1"/><circle cx="10" cy="20" r="4.5" fill="none" stroke="#1B1F4A" stroke-width="1.1"/>
      <circle cx="30" cy="20" r="4.5" fill="none" stroke="#1B1F4A" stroke-width="1.1"/><circle cx="20" cy="30" r="4.5" fill="none" stroke="#1B1F4A" stroke-width="1.1"/>
    </pattern>
    <symbol id="fita" viewBox="0 0 210 270">
      <path d="M40 262C60 196 162 126 152 62 146 22 76 16 64 54" fill="none" stroke="#1B1F4A" stroke-width="44"/>
      <path d="M40 262C60 196 162 126 152 62 146 22 76 16 64 54" fill="none" stroke="url(#pecas)" stroke-width="38"/>
      <path d="M64 54C54 104 124 178 172 262" fill="none" stroke="#1B1F4A" stroke-width="44"/>
      <path d="M64 54C54 104 124 178 172 262" fill="none" stroke="url(#pecas)" stroke-width="38"/>
    </symbol>''', s, flags=re.S)

s = s.replace('  <svg class="cordao" viewBox="0 0 400 60" preserveAspectRatio="none" aria-hidden="true"><path d="M-10 6 Q200 70 410 6" stroke="url(#pecas)" stroke-width="22" fill="none"/></svg>\n', '')
s = s.replace('<small class="kicker">Para pais · TDAH e autismo</small>', '<svg class="fita fita-hero" aria-hidden="true"><use href="#fita"/></svg>\n    <small class="kicker">Para pais · TDAH e autismo</small>')
s = s.replace('<svg class="cordao mini" viewBox="0 0 400 40" preserveAspectRatio="none" aria-hidden="true"><path d="M0 20 H400" stroke="url(#pecas)" stroke-width="22"/></svg>', '<svg class="fita fita-compra" aria-hidden="true"><use href="#fita"/></svg>')

# boletim antes/depois (depois da seção dor)
materias = [("Português", 4.5, 9.0), ("Matemática", 3.8, 8.5), ("Ciências", 5.0, 10.0), ("História", 4.2, 9.5), ("Geografia", 5.5, 9.0), ("Inglês", 4.0, 8.8)]
linhas = "\n".join(f'        <tr><td>{m}</td><td class="nota-bar"><i style="--a:{a*10:.0f}%;--d:{d*10:.0f}%"></i></td><td class="n" data-a="{a:.1f}" data-d="{d:.1f}">{a:.1f}</td></tr>' for m, a, d in materias)
boletim = f'''
<!-- BOLETIM -->
<section class="boletim" id="boletim">
  <h2>O boletim do <span class="grad">Lucas</span></h2>
  <p class="sub">3 meses de Método NeuroFoco. Toque para comparar.</p>
  <div class="troca" role="tablist" aria-label="Comparar boletim">
    <button role="tab" aria-selected="true" data-estado="antes">Antes</button>
    <button role="tab" aria-selected="false" data-estado="depois">Depois do NeuroFoco</button>
  </div>
  <div class="papel" data-estado="antes">
    <div class="cab"><b>BOLETIM ESCOLAR · 2º BIMESTRE</b><span>Aluno: Lucas · 4º ano B</span></div>
    <table>
      <thead><tr><th>Matéria</th><th></th><th>Nota</th></tr></thead>
      <tbody>
{linhas}
      </tbody>
    </table>
    <div class="obs">
      <p><span>Atenção em aula</span><b class="ant">Dispersa</b><b class="dep">Ótima</b></p>
      <p><span>Convívio com colegas</span><b class="ant">Isolado</b><b class="dep">Participa</b></p>
      <p><span>Tarefas de casa</span><b class="ant">Incompletas</b><b class="dep">Em dia</b></p>
    </div>
    <div class="carimbo"><span class="ant">RECUPERAÇÃO</span><span class="dep">APROVADO ★</span></div>
  </div>
  <small class="aviso-bol">Boletim ilustrativo do Lucas, personagem da turma NeuroFoco. Cada criança evolui no seu ritmo.</small>
</section>
'''
s = s.replace('<!-- PRODUTO -->', boletim + '\n<!-- PRODUTO -->')

# o que você recebe: mockups reais
s = re.sub(r'<!-- PRODUTO -->.*?</section>', '''<!-- PRODUTO -->
<section class="dentro" id="dentro">
  <h2>O que você <span class="grad">recebe</span></h2>
  <p class="sub">4 e-books ilustrados para ler no celular ou imprimir.</p>
  <div class="pilha-kit" aria-hidden="true">
    <img src="img/produtos/04-guia-escola-parceira.png" alt="" class="k4"><img src="img/produtos/03-kit-imprimivel.png" alt="" class="k3">
    <img src="img/produtos/02-aprender-do-jeito-autista.png" alt="" class="k2"><img src="img/produtos/01-metodo-neurofoco-tdah.png" alt="" class="k1">
  </div>
  <div class="carrossel">
    <article class="prod"><img src="img/produtos/01-metodo-neurofoco-tdah.png" alt="Livro Método NeuroFoco: TDAH" loading="lazy"><span class="selo">Principal</span><h3>Método NeuroFoco: TDAH</h3><p>12 capítulos e plano de 21 dias.</p></article>
    <article class="prod"><img src="img/produtos/02-aprender-do-jeito-autista.png" alt="Livro Aprender do jeito autista" loading="lazy"><span class="selo">Bônus</span><h3>Aprender do jeito autista</h3><p>Agenda visual, sensorial e crises.</p></article>
    <article class="prod"><img src="img/produtos/03-kit-imprimivel.png" alt="Livro Kit Imprimível" loading="lazy"><span class="selo">Bônus</span><h3>Kit Imprimível</h3><p>Rotina, checklist, pontos e cartões.</p></article>
    <article class="prod"><img src="img/produtos/04-guia-escola-parceira.png" alt="Livro Escola Parceira" loading="lazy"><span class="selo">Bônus</span><h3>Escola Parceira</h3><p>Direitos, PEI e carta pronta.</p></article>
  </div>
</section>''', s, count=1, flags=re.S)

# rodapé que converte
s = re.sub(r'<footer class="rodape">.*?</footer>', '''<footer class="rodape">
  <a href="#inicio" class="logo">neuro<span>foco</span><i></i></a>
  <p class="fecho">Hoje à noite a lição pode ser diferente.<br>Comece agora por <b>R$ 29,90</b>.</p>
  <a href="#comprar" class="btn btn-sol" data-checkout>Quero começar hoje</a>
  <p>Instagram e TikTok: <a href="https://instagram.com/neurofoco.aprende" rel="noopener">@neurofoco.aprende</a> · © 2026</p>
</footer>''', s, flags=re.S)

s = s.replace('<a href="#comprar" class="btn btn-sol" data-checkout>Comprar agora</a>\n</div>', '<a href="#comprar" class="btn btn-sol" data-checkout>Quero o kit →</a>\n</div>')
s = s.replace('<meta property="og:image" content="img/turma.jpg">', '<meta property="og:image" content="img/turma.jpg">\n<link rel="preload" as="image" href="img/turma.jpg">')
p.write_text(s, encoding="utf-8"); print("ok")
