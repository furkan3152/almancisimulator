#!/bin/bash
# Kullanım: UNITY=/yol/Editor/Data Tools/test/calistir.sh
set -e; K=$(cd "$(dirname "$0")/../.." && pwd); U=${UNITY:-$HOME/Unity/Hub/Editor/6000.3.31f1/Editor/Data}; T=$(mktemp -d); DN=$U/NetCoreRuntime/dotnet; C=$(find $U/DotNetSdkRoslyn -name csc.dll | head -1)
R="-r:$U/NetStandard/ref/2.1.0/netstandard.dll -r:$U/Managed/UnityEngine/UnityEngine.CoreModule.dll -r:$U/Managed/UnityEngine/UnityEngine.JSONSerializeModule.dll"; cp $U/Managed/UnityEngine/UnityEngine.{CoreModule,JSONSerializeModule,SharedInternalsModule}.dll $T
$DN $C -nologo -noconfig -nostdlib+ -langversion:9 -t:exe $R -out:$T/t.dll $K/Assets/Scripts/Durum.cs $K/Tools/test/DurumTest.cs
V=$(ls $U/NetCoreRuntime/shared/Microsoft.NETCore.App | tail -1); echo "{\"runtimeOptions\":{\"tfm\":\"net${V%.*}\",\"framework\":{\"name\":\"Microsoft.NETCore.App\",\"version\":\"$V\"}}}" > $T/t.runtimeconfig.json; $DN $T/t.dll; rm -rf "$T"
