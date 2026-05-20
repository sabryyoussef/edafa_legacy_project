# Export Jet MDB tables to migration/cleaned_csv (host-side, offline copy only).
param(
    [string]$MdbPath = "C:\windows_xp\bridge\exports\offline\Dayworks_fixed.mdb",
    [string]$OutDir = "",
    [string]$Password = "1.1"
)
$ErrorActionPreference = "Stop"
$scriptRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
if (-not $OutDir) {
    $OutDir = Join-Path (Split-Path -Parent $scriptRoot) "cleaned_csv"
}
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
if (-not (Test-Path $MdbPath)) { throw "MDB not found: $MdbPath" }

$tables = @(
    @{ Name = "EMPLOYEES"; Out = "employees.csv"; Query = "SELECT ID AS code, shortname AS name, STATUS AS active_legacy FROM EMPLOYEES" },
    @{ Name = "projects"; Out = "projects.csv"; Query = "SELECT ID AS code, shortname AS name, status AS status_code FROM projects" },
    @{ Name = "groups"; Out = "groups.csv"; Query = "SELECT ID AS code, shortname AS name, enddate AS end_date FROM groups" },
    @{ Name = "DAYWORK"; Out = "daywork.csv"; Query = "SELECT TheDate AS work_date, Status AS status_on, Hours AS hours, note FROM DAYWORK" },
    @{
        Name = "DayWork_List"; Out = "daywork_line.csv"; Query = @"
SELECT TheDate AS work_date, IDEmp AS employee_code, IDGroup AS group_code,
       IDPro1 AS project1_code, HourPro1 AS hour_pro1, S AS emp_status
FROM DayWork_List
"@
    }
)

function Get-MdbConnection($path, $pwd) {
    $providers = @(
        "Provider=Microsoft.Jet.OLEDB.4.0;Data Source=$path;Jet OLEDB:Database Password=$pwd;",
        "Provider=Microsoft.ACE.OLEDB.12.0;Data Source=$path;Jet OLEDB:Database Password=$pwd;"
    )
    foreach ($cs in $providers) {
        try {
            $c = New-Object System.Data.OleDb.OleDbConnection($cs)
            $c.Open()
            return $c
        } catch {
            Write-Warning "Provider failed: $cs — $($_.Exception.Message)"
        }
    }
    throw "No working Jet/ACE OLEDB provider. Install Microsoft Access Database Engine."
}

$conn = Get-MdbConnection $MdbPath $Password
foreach ($t in $tables) {
    $outPath = Join-Path $OutDir $t.Out
    Write-Host "Export $($t.Name) -> $outPath"
    $cmd = $conn.CreateCommand()
    $cmd.CommandText = $t.Query
    $adapter = New-Object System.Data.OleDb.OleDbDataAdapter $cmd
    $table = New-Object System.Data.DataTable
    [void]$adapter.Fill($table)
    $rows = @()
    $headers = ($table.Columns | ForEach-Object { $_.ColumnName }) -join ","
    $rows += $headers
    foreach ($row in $table.Rows) {
        $vals = @()
        foreach ($col in $table.Columns) {
            $v = $row[$col]
            if ($null -eq $v -or [DBNull]::Value.Equals($v)) { $vals += "" }
            elseif ($v -is [datetime]) { $vals += $v.ToString("yyyy-MM-dd") }
            elseif ($v -is [bool]) { $vals += $(if ($v) { "1" } else { "0" }) }
            else {
                $s = "$v".Replace('"', '""')
                if ($s.Contains(",") -or $s.Contains("`n") -or $s.Contains("`r")) {
                    $vals += '"' + $s + '"'
                } else {
                    $vals += $s
                }
            }
        }
        $rows += ($vals -join ",")
    }
    $rows | Out-File -FilePath $outPath -Encoding utf8
    Write-Host "  rows: $($table.Rows.Count)"
}
$conn.Close()
Write-Host "Done. Output: $OutDir"
