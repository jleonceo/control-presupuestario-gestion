<#
.SYNOPSIS
    Pregunta 3 de Coureval hecha en Access 2007 (motor ACE 12), como segunda via del calculo de Python.

.DESCRIPTION
    Pregunta 3: que pedidos llevan mas de seis meses abiertos y por cuantos euros; cuanto gasto hay en un centro y una
    cuenta sin presupuesto. Reglas: D3 (pedido antiguo) y D10 (gasto sin presupuesto) de
    docs/negocio/reglas-negocio.md, y el apartado "El pedido, la entrada y la factura" (real = lo
    recibido; comprometido = pedido menos recibido). La logica es la de las funciones pedidos_abiertos y
    gasto_sin_presupuesto de scripts/07_indicadores.py, repetida en SQL de Access.

    Que hace:
      1. Borra la base si existe y crea una nueva .accdb con ACE 12 (ADOX).
      2. VINCULA las cuatro tablas CSV que hacen falta (pedidos, extracto_sap, presupuesto, cuentas) con el
         controlador de texto; los tipos los da el schema.ini de la carpeta de datos. No copia datos.
      3. Crea dos consultas guardadas (q_pedidos_antiguos y q_gasto_sin_presupuesto) y una auxiliar
         (q_aux_presupuesto_anual).
      4. Exporta cada consulta a CSV en la carpeta de salidas, con punto decimal.

    Hay que lanzarlo con la PowerShell de 32 bits, porque el motor ACE 12 instalado es de 32 bits:
      %SystemRoot%\SysWOW64\WindowsPowerShell\v1.0\powershell.exe -NoProfile -ExecutionPolicy Bypass `
          -File scripts\08_access_pregunta3.ps1

.PARAMETER Datos
    Carpeta con los CSV y su schema.ini. Por defecto data\raw del caso (solo lectura).
.PARAMETER Base
    Ruta de la base .accdb que se crea. Por defecto access\control_presupuestario_pregunta3.accdb.
.PARAMETER Salidas
    Carpeta de los CSV exportados. Por defecto la carpeta "salidas" junto a la base.
.PARAMETER FechaAntiguo
    D3: un pedido es antiguo si su fecha de pedido es esta o anterior (AAAA-MM-DD). Por defecto 2026-04-30.
#>
param(
    [string]$Datos = "",
    [string]$Base = "",
    [string]$Salidas = "",
    [string]$FechaAntiguo = "2026-04-30"
)

$ErrorActionPreference = "Stop"

# =====================================================================================================================
# 0 · Configuracion
# =====================================================================================================================

# --- 0.1 · Rutas, todas desde la carpeta del caso ----------------------------------------------------------------
$Caso = Split-Path -Parent $PSScriptRoot
if ($Datos -eq "") { $Datos = Join-Path $Caso "data\raw" }
if ($Base -eq "") { $Base = Join-Path $Caso "access\control_presupuestario_pregunta3.accdb" }
$Datos = (Resolve-Path -LiteralPath $Datos).Path
$Base = [System.IO.Path]::GetFullPath($Base)
if ($Salidas -eq "") { $Salidas = Join-Path (Split-Path -Parent $Base) "salidas" }
$Salidas = [System.IO.Path]::GetFullPath($Salidas)

# --- 0.2 · Tablas CSV que se vinculan ----------------------------------------------------------------------------
$Tablas = @("pedidos", "extracto_sap", "presupuesto", "cuentas")

# --- 0.3 · Fecha de pedido antiguo (D3), validada antes de entrar en el SQL ------------------------------------------
if ($FechaAntiguo -notmatch '^\d{4}-\d{2}-\d{2}$') { throw "FechaAntiguo tiene que ser AAAA-MM-DD: $FechaAntiguo" }

# =====================================================================================================================
# 1 · Funciones
# =====================================================================================================================

function Exportar-Consulta($cn, $consulta, $ruta) {
    # Escribe el resultado de una consulta en un CSV UTF-8 sin BOM, con punto decimal, fechas AAAA-MM-DD y
    # los vacios como campo vacio.
    $inv = [System.Globalization.CultureInfo]::InvariantCulture
    $rs = New-Object -ComObject ADODB.Recordset
    $rs.Open("SELECT * FROM [$consulta]", $cn, 0, 1)
    $n = $rs.Fields.Count
    $lineas = New-Object System.Collections.Generic.List[string]
    $nombres = @(); for ($i = 0; $i -lt $n; $i++) { $nombres += $rs.Fields.Item($i).Name }
    $lineas.Add(($nombres -join ","))
    while (-not $rs.EOF) {
        $campos = @()
        for ($i = 0; $i -lt $n; $i++) {
            $v = $rs.Fields.Item($i).Value
            if ($v -is [System.DBNull] -or $null -eq $v) { $t = "" }
            elseif ($v -is [datetime]) { $t = $v.ToString("yyyy-MM-dd", $inv) }
            elseif ($v -is [double] -or $v -is [decimal] -or $v -is [single]) { $t = ([double]$v).ToString("0.00", $inv) }
            else { $t = [string]::Format($inv, "{0}", $v) }
            if ($t -match '[",\r\n]') { $t = '"' + $t.Replace('"', '""') + '"' }
            $campos += $t
        }
        $lineas.Add(($campos -join ","))
        $rs.MoveNext()
    }
    $rs.Close()
    $enc = New-Object System.Text.UTF8Encoding($false)
    # Se abre el fichero en exclusiva y se sobrescribe. Con File.WriteAllText sobre el CSV de una ejecucion anterior
    # Windows daba "acceso denegado" en esta maquina; abrirlo antes con acceso de lectura y escritura lo evita.
    $bytes = $enc.GetBytes(($lineas -join "`r`n") + "`r`n")
    $fs = [System.IO.File]::Open($ruta, [System.IO.FileMode]::OpenOrCreate, [System.IO.FileAccess]::ReadWrite, [System.IO.FileShare]::None)
    try { $fs.SetLength(0); $fs.Write($bytes, 0, $bytes.Length) } finally { $fs.Close() }
    return ($lineas.Count - 1)
}

function Crear-Consulta($cat, $nombre, $sql) {
    # Guarda una consulta SELECT en la base (ADOX.Views, que admite subconsultas; CREATE VIEW no las admite).
    $cmd = New-Object -ComObject ADODB.Command
    $cmd.CommandText = $sql
    $cat.Views.Append($nombre, $cmd)
}

# =====================================================================================================================
# 2 · Ejecucion
# =====================================================================================================================

$cat = $null; $cn = $null
try {
    # --- 2.1 · Base nueva -------------------------------------------------------------------------------------------
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $Base) | Out-Null
    New-Item -ItemType Directory -Force -Path $Salidas | Out-Null
    foreach ($f in @($Base, ([System.IO.Path]::ChangeExtension($Base, ".laccdb")))) {
        if (Test-Path -LiteralPath $f) { Remove-Item -LiteralPath $f -Force }
    }
    $conexion = "Provider=Microsoft.ACE.OLEDB.12.0;Data Source=$Base"
    $cat = New-Object -ComObject ADOX.Catalog
    $cat.Create($conexion) | Out-Null

    # --- 2.2 · Vinculo de las tablas CSV (los tipos salen del schema.ini de la carpeta de datos) ------------------------
    foreach ($nombre in $Tablas) {
        if (-not (Test-Path -LiteralPath (Join-Path $Datos "$nombre.csv"))) { throw "Falta $nombre.csv en $Datos" }
        $t = New-Object -ComObject ADOX.Table
        $t.Name = $nombre
        $t.ParentCatalog = $cat
        $t.Properties.Item("Jet OLEDB:Create Link").Value = $true
        $t.Properties.Item("Jet OLEDB:Link Provider String").Value = "Text;DATABASE=$Datos;HDR=Yes"
        $t.Properties.Item("Jet OLEDB:Remote Table Name").Value = "$nombre#csv"
        $cat.Tables.Append($t)
    }

    # --- 2.3 · Consultas guardadas ------------------------------------------------------------------------------------

    # D10, paso previo: presupuesto de cada ano, centro y cuenta (suma de sus meses)
    Crear-Consulta $cat "q_aux_presupuesto_anual" (
        "SELECT ejercicio, centro_coste, cuenta, Sum(importe) AS importe_anual " +
        "FROM presupuesto GROUP BY ejercicio, centro_coste, cuenta")

    # D3: pedidos abiertos (recibido menor que pedido), con su comprometido (pedido menos recibido) y si son
    # antiguos (fecha de pedido en la fecha de corte o antes, aunque se haya recibido una parte)
    Crear-Consulta $cat "q_pedidos_antiguos" (
        "SELECT p.pedido, p.fecha_pedido, p.centro_coste, p.elemento_pep, p.cuenta, p.importe_pedido, " +
        "p.importe_recibido, Round(p.importe_pedido - p.importe_recibido, 2) AS comprometido, " +
        "IIf(p.fecha_pedido <= #$FechaAntiguo#, 1, 0) AS antiguo " +
        "FROM pedidos AS p WHERE p.importe_recibido < p.importe_pedido " +
        "ORDER BY p.fecha_pedido, p.pedido")

    # D10: partidas de gasto con centro cuyo ano, centro y cuenta no tienen presupuesto, o lo tienen a cero
    Crear-Consulta $cat "q_gasto_sin_presupuesto" (
        "SELECT e.id_apunte, e.fecha_contabilizacion, Year(e.fecha_contabilizacion) AS anio, e.centro_coste, " +
        "e.cuenta, e.importe " +
        "FROM extracto_sap AS e " +
        "WHERE e.cuenta IN (SELECT c.cuenta FROM cuentas AS c WHERE c.naturaleza = 'gasto') " +
        "AND Len(e.centro_coste & '') > 0 " +
        "AND NOT EXISTS (SELECT 1 FROM q_aux_presupuesto_anual AS a " +
        "WHERE a.ejercicio = Year(e.fecha_contabilizacion) AND a.centro_coste = e.centro_coste " +
        "AND a.cuenta = e.cuenta AND a.importe_anual <> 0) " +
        "ORDER BY e.id_apunte")

    # --- 2.4 · Exportacion a CSV (la conexion se abre ahora, con las consultas ya guardadas) ----------------------------
    $cn = New-Object -ComObject ADODB.Connection
    $cn.Open($conexion)
    foreach ($q in @("q_pedidos_antiguos", "q_gasto_sin_presupuesto")) {
        $filas = Exportar-Consulta $cn $q (Join-Path $Salidas "$q.csv")
        Write-Output "$q : $filas filas -> $(Join-Path $Salidas "$q.csv")"
    }
    $cn.Close()
    Write-Output "Base: $Base"
    $codigo = 0
}
catch {
    Write-Error ("Error: " + $_.Exception.Message)
    $codigo = 1
}
finally {
    if ($cn -ne $null -and $cn.State -ne 0) { $cn.Close() }
    if ($cat -ne $null -and $cat.ActiveConnection -ne $null) { try { $cat.ActiveConnection.Close() } catch {} }
    foreach ($o in @($cn, $cat)) { if ($o -ne $null) { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($o) } }
}
exit $codigo
