using System;
using System.IO;
using System.Security.Cryptography;

internal static class PackageHost
{
    private static void Main(string[] args)
    {
        if (args is ["read", var update, var dlc])
        {
            GroundCuphead104.Read(update, "source", false);
            GroundCuphead104.Read(dlc, "source", true);
            return;
        }
        if (args is not ["package", var original])
            throw new ArgumentException("Expected read UPDATE DLC or package BASE.");

        const string output = "verified.pkg";
        GroundCuphead104.Run(original, "source", "build", output);
        using var stream = File.OpenRead(output);
        if (stream.Length != 505413632)
            throw new InvalidDataException("Unexpected package size.");
        stream.Position = 0x1000;
        byte[] signature = new byte[256];
        stream.ReadExactly(signature);
        string digest = Convert.ToHexString(SHA256.HashData(signature)).ToLowerInvariant();
        if (digest != "9151100b9f846594c843ad663a00c75b864e2a6d3310e7a34e182281bfc16d3a")
            throw new InvalidDataException("Unexpected release header signature.");
        Console.WriteLine("Verified header signature SHA-256 " + digest);
    }
}
