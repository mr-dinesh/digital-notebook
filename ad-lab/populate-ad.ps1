<#
 populate-ad.ps1 - fill the lab.local domain with users, groups and deliberate
 misconfigurations for attack practice. LAB ONLY: isolated 'adlab' network.
 Run on DC01 as Administrator. Safe to re-run: existing objects are skipped.

 Planted weaknesses (see summary at the end):
   svc_sql, svc_backup, svc_web  Kerberoastable (SPN + weak password)
   legacy_app                    AS-REP roastable (pre-auth disabled)
   svc_web                       unconstrained delegation
   mdesai                        password sitting in the Description field
   Helpdesk group                can reset vmenon's password (ACL abuse)
   Lockout disabled, weak-but-"complex" passwords  -> password spraying
#>
$ErrorActionPreference = 'Stop'
Import-Module ActiveDirectory

$dom  = Get-ADDomain
$root = $dom.DistinguishedName
$dns  = $dom.DNSRoot

# --- password policy: complexity on, lockout off (so spraying works) ---
Set-ADDefaultDomainPasswordPolicy -Identity $dns -ComplexityEnabled $true `
    -MinPasswordLength 7 -LockoutThreshold 0

# --- OUs ---
function Ensure-OU($name, $path) {
    $dn = "OU=$name,$path"
    if (-not (Get-ADOrganizationalUnit -Filter "DistinguishedName -eq '$dn'" -ErrorAction SilentlyContinue)) {
        New-ADOrganizationalUnit -Name $name -Path $path -ProtectedFromAccidentalDeletion $false
        Write-Host "OU    $dn"
    }
    return $dn
}
$corp   = Ensure-OU 'Corp' $root
$ouUser = Ensure-OU 'Users' $corp
$ouAdm  = Ensure-OU 'Admins' $corp
$ouSvc  = Ensure-OU 'ServiceAccounts' $corp
$ouGrp  = Ensure-OU 'Groups' $corp
$null   = Ensure-OU 'Servers' $corp

# --- groups ---
$depts = 'IT','HR','Finance','Sales','Helpdesk'
foreach ($g in $depts) {
    if (-not (Get-ADGroup -Filter "Name -eq '$g'" -ErrorAction SilentlyContinue)) {
        New-ADGroup -Name $g -GroupScope Global -Path $ouGrp
        Write-Host "GROUP $g"
    }
}

# --- users ---
function Ensure-User($sam, $given, $sur, $pass, $path, $dept, $desc) {
    if (Get-ADUser -Filter "SamAccountName -eq '$sam'" -ErrorAction SilentlyContinue) { return }
    $p = @{
        SamAccountName = $sam; UserPrincipalName = "$sam@$dns"
        Name = "$given $sur"; GivenName = $given; Surname = $sur
        Path = $path; Enabled = $true; PasswordNeverExpires = $true
        AccountPassword = (ConvertTo-SecureString $pass -AsPlainText -Force)
    }
    if ($dept) { $p.Department = $dept }
    if ($desc) { $p.Description = $desc }
    New-ADUser @p
    if ($dept) { Add-ADGroupMember -Identity $dept -Members $sam }
    Write-Host "USER  $sam"
}

$people = @(
 @('asharma','Anita','Sharma','Spring2024!','HR'),
 @('rkumar','Ravi','Kumar','Welcome1!','Finance'),
 @('pnair','Priya','Nair','Summer2024!','Sales'),
 @('vmenon','Vikram','Menon','Passw0rd123','IT'),
 @('sreddy','Sunita','Reddy','Winter2024!','HR'),
 @('kiyer','Karthik','Iyer','Monsoon#24','Finance'),
 @('mdesai','Meera','Desai','Password1!','Sales'),
 @('arao','Arjun','Rao','Qwerty@123','IT'),
 @('dgupta','Deepa','Gupta','Helpdesk#1','Helpdesk'),
 @('nsingh','Nikhil','Singh','Changeme123','Helpdesk'),
 @('jpatel','Jaya','Patel','Diwali2024!','Finance'),
 @('tbose','Tarun','Bose','Lab@12345','Sales')
)
foreach ($u in $people) {
    $desc = $null
    if ($u[0] -eq 'mdesai') { $desc = 'Temp password set by helpdesk: Password1!' }
    Ensure-User $u[0] $u[1] $u[2] $u[3] $ouUser $u[4] $desc
}

# --- privileged account (strong password, Domain Admin) ---
Ensure-User 'adm_vmenon' 'Vikram' 'Menon (admin)' 'Th1s!sNotGu3ssable-77' $ouAdm $null 'Domain admin account'
Add-ADGroupMember -Identity 'Domain Admins' -Members 'adm_vmenon' -ErrorAction SilentlyContinue

# --- service accounts: Kerberoastable ---
Ensure-User 'svc_sql'    'SQL'    'Service'    'Summer2020!' $ouSvc $null 'SQL Server service'
Ensure-User 'svc_backup' 'Backup' 'Service'    'Backup2019!' $ouSvc $null 'Backup agent'
Ensure-User 'svc_web'    'Web'    'Service'    'Websvc123!'  $ouSvc $null 'IIS app pool'
Set-ADUser svc_sql    -ServicePrincipalNames @{Add="MSSQLSvc/sql01.${dns}:1433"}
Set-ADUser svc_backup -ServicePrincipalNames @{Add="backup/bk01.$dns"}
Set-ADUser svc_web    -ServicePrincipalNames @{Add="HTTP/web01.$dns"}
Add-ADGroupMember -Identity 'Backup Operators' -Members 'svc_backup' -ErrorAction SilentlyContinue
Set-ADAccountControl svc_web -TrustedForDelegation $true   # unconstrained delegation

# --- AS-REP roastable ---
Ensure-User 'legacy_app' 'Legacy' 'App' 'Legacy2018!' $ouSvc $null 'Old app, pre-auth off'
Set-ADAccountControl legacy_app -DoesNotRequirePreAuth $true

# --- ACL abuse: Helpdesk may reset vmenon's password ---
# (Not done on adm_vmenon: AdminSDHolder would wipe the ACL within an hour.)
$target = Get-ADUser vmenon
$grp    = Get-ADGroup Helpdesk
$path   = "AD:$($target.DistinguishedName)"
$acl    = Get-Acl $path
$forceChangePw = [guid]'00299570-246d-11d0-a768-00aa006e0529'
$rule = New-Object System.DirectoryServices.ActiveDirectoryAccessRule(
    $grp.SID, 'ExtendedRight', 'Allow', $forceChangePw)
$acl.AddAccessRule($rule)
Set-Acl $path $acl

Write-Host "`nDone. Users: $((Get-ADUser -Filter * -SearchBase $corp).Count)  Groups: $((Get-ADGroup -Filter * -SearchBase $ouGrp).Count)"
Write-Host "Kerberoastable:"; Get-ADUser -Filter 'ServicePrincipalName -like "*"' -Properties ServicePrincipalName | Where-Object SamAccountName -ne 'krbtgt' | Select SamAccountName, ServicePrincipalName | Format-Table -AutoSize
Write-Host "AS-REP roastable:"; Get-ADUser -Filter 'DoesNotRequirePreAuth -eq $true' | Select SamAccountName | Format-Table -AutoSize
