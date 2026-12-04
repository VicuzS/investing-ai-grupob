import json, sys, math, copy

REQ = ["contrato", "origen", "corte", "aviso", "fichas", "explicaciones", "optimizacion", "monitoreo", "auditoria"]

def validar(d):
    errores=[]
    if d.get("contrato") != "investing-ai-transparencia/1.0": errores.append("contrato inválido")
    errores += [f"falta clave: {k}" for k in REQ if k not in d]
    familias={f.get("familia") for f in d.get("fichas",[]) }
    if not {"clasificacion","optimizacion"}.issubset(familias): errores.append("faltan familias de fichas")
    for f in d.get("fichas",[]):
        if not f.get("nombre") or not f.get("familia") or not f.get("metrica",{}).get("nombre"): errores.append(f"ficha incompleta: {f.get('id')}")
        ic=f.get("metrica",{}).get("ic95")
        if ic is not None and (len(ic)!=2 or ic[0]>ic[1]): errores.append(f"IC inválido: {f.get('id')}")
    for e in d.get("explicaciones",[]):
        for loc in e.get("locales",[]):
            contrib=loc.get("contribuciones_completas", loc.get("contribuciones", []))
            if all(k in loc for k in ("base","salida")) and len(contrib)>=10:
                suma=float(loc["base"])+sum(float(x.get("valor",0)) for x in contrib)
                if abs(suma-float(loc["salida"]))>1e-3: errores.append(f"aditividad SHAP: {e.get('id')}")
    for o in d.get("optimizacion",[]):
        for row in o.get("comparacion_topes",[]):
            if "suma_euler" in row and "volatilidad_pct" in row and abs(float(row["suma_euler"])*100-float(row["volatilidad_pct"]))>1e-2: errores.append("cuadre Euler")
            if "suma_shapley_sharpe" in row and "v_todos_sharpe" in row and abs(float(row["suma_shapley_sharpe"])-float(row["v_todos_sharpe"]))>1e-3: errores.append("cuadre Shapley Sharpe")
    if not isinstance(d.get("auditoria"),dict): errores.append("auditoria inválida")
    return errores

def main(path):
    d=json.load(open(path,encoding="utf-8")); e=validar(d)
    if e:
        print("FALLA"); print("\n".join(e)); return 1
    print("OK: contrato válido",d["contrato"],"| fichas",len(d["fichas"])); return 0

if __name__ == "__main__": sys.exit(main(sys.argv[1] if len(sys.argv)>1 else "../contrato/investing_ai_transparencia.json"))
