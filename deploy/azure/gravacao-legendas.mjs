// Camada de legendas, cursor e cartao final que os scripts de gravacao (gravar-roteiro.mjs e gravar-passeio.mjs) injetam em
// toda pagina: `ctx.addInitScript(instalarOverlay)`. A funcao roda DENTRO do navegador, por isso nao pode usar nada de fora dela.
// Dentro da pagina: window.__demo.passo(texto), window.__demo.legenda(texto) e window.__demo.cartao(titulo, linhas).
export function instalarOverlay() {
  const S = sessionStorage
  const montar = () => {
    if (document.getElementById('__demo') || !document.body) return
    const raiz = document.createElement('div')
    raiz.id = '__demo'
    raiz.style.cssText = 'position:fixed;left:0;top:0;right:0;bottom:0;pointer-events:none;z-index:2147483647;font-family:Segoe UI,Arial,sans-serif'
    const barra = document.createElement('div')
    barra.id = '__barra'
    barra.style.cssText = 'position:absolute;left:0;right:0;bottom:0;padding:10px 28px 14px;background:rgba(8,38,43,0.93);color:#fff;display:none'
    const linha1 = document.createElement('div')
    linha1.id = '__l1'
    linha1.style.cssText = 'font-size:13px;color:#8fd3dc;letter-spacing:0.3px;margin-bottom:4px'
    const linha2 = document.createElement('div')
    linha2.id = '__l2'
    linha2.style.cssText = 'font-size:21px;line-height:1.3'
    barra.appendChild(linha1)
    barra.appendChild(linha2)
    const cursor = document.createElement('div')
    cursor.id = '__cur'
    cursor.style.cssText = 'position:absolute;left:-100px;top:-100px;width:24px;height:24px;border-radius:50%;background:rgba(255,90,60,0.55);border:2px solid #fff;box-shadow:0 0 0 2px rgba(0,0,0,0.4);margin-left:-12px;margin-top:-12px'
    const cartao = document.createElement('div')
    cartao.id = '__cartao'
    cartao.style.cssText = 'position:absolute;left:0;top:0;right:0;bottom:0;background:#0d4a52;color:#fff;display:none;flex-direction:column;align-items:center;justify-content:center;text-align:center'
    raiz.appendChild(barra)
    raiz.appendChild(cursor)
    raiz.appendChild(cartao)
    document.body.appendChild(raiz)
    addEventListener('mousemove', (e) => {
      cursor.style.left = e.clientX + 'px'
      cursor.style.top = e.clientY + 'px'
    }, true)
    addEventListener('mousedown', (e) => {
      const r = document.createElement('div')
      r.style.cssText = `position:absolute;left:${e.clientX}px;top:${e.clientY}px;width:10px;height:10px;margin-left:-5px;margin-top:-5px;border-radius:50%;border:3px solid #ff5a3c`
      raiz.appendChild(r)
      const a = r.animate([{ transform: 'scale(1)', opacity: 1 }, { transform: 'scale(7)', opacity: 0 }], { duration: 500 })
      a.onfinish = () => r.remove()
    }, true)
    setInterval(() => { render() }, 400)
    render()
  }
  const render = () => {
    const l1 = document.getElementById('__l1')
    if (!l1) return
    const passo = S.getItem('demo.passo') ?? ''
    const leg = S.getItem('demo.leg') ?? ''
    const barra = document.getElementById('__barra')
    l1.textContent = passo + (passo ? '   |   ' : '') + location.href.replace(/^https?:\/\//, 'https://')
    document.getElementById('__l2').textContent = leg
    barra.style.display = leg || passo ? 'block' : 'none'
    const c = document.getElementById('__cartao')
    const dados = S.getItem('demo.cartao')
    if (dados) {
      const { titulo, linhas } = JSON.parse(dados)
      if (c.dataset.k !== dados) {
        c.dataset.k = dados
        c.textContent = ''
        const t = document.createElement('div')
        t.style.cssText = 'font-size:40px;font-weight:700;margin-bottom:28px'
        t.textContent = titulo
        c.appendChild(t)
        for (const l of linhas) {
          const d = document.createElement('div')
          d.style.cssText = 'font-size:26px;margin:7px 0;color:#d4f1f4'
          d.textContent = l
          c.appendChild(d)
        }
      }
      c.style.display = 'flex'
    } else {
      c.style.display = 'none'
    }
  }
  window.__demo = {
    passo: (t) => { S.setItem('demo.passo', t); render() },
    legenda: (t) => { S.setItem('demo.leg', t); render() },
    cartao: (titulo, linhas) => { S.setItem('demo.cartao', JSON.stringify({ titulo, linhas })); render() },
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', montar)
  else montar()
}
