using System;
using System.Collections;
using UnityEngine;

/// <summary>"Kal" sonunda açılan büfenin görünürlüğü.</summary>
public class Dukkan : MonoBehaviour { public static Dukkan I; public GameObject Bufe; void Awake() => I = this; public void Uygula() { if (Bufe) Bufe.SetActive(Oyun.I.D.bufeSeviye > 0); } }
