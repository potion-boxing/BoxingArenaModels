using System;
using System.Reflection;
using UnityEngine;

namespace Potion.Boxing
{
    // Keep Cinemachine and Studio.CameraControl.LateUpdate running. Only veto input.
    internal sealed class CameraInput
    {
        readonly FieldInfo condition;
        readonly Delegate veto;
        Behaviour owner;

        public CameraInput(Type type)
        {
            if (type == null) return;
            condition = type.GetField("noCtrlCondition", BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance);
            if (condition == null || !typeof(Delegate).IsAssignableFrom(condition.FieldType)) return;
            veto = Delegate.CreateDelegate(condition.FieldType, typeof(CameraInput).GetMethod("Block"), false);
        }

        public static bool Block() { return true; }
        public void Capture(Behaviour control)
        {
            if (!control || owner || veto == null) return;
            var before = (Delegate)condition.GetValue(control);
            condition.SetValue(control, Delegate.Combine(before, veto));
            owner = control;
        }

        public void Release()
        {
            if (owner)
                condition.SetValue(owner, Delegate.Remove((Delegate)condition.GetValue(owner), veto));
            owner = null;
        }
    }
}
