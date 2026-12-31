using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace DontCallMe.Story
{
    /// <summary>
    /// What chapter 3 brought to the stage: Ms. Seo's car (the city past its windows, the wheel, the leaf on its thread, the
    /// phone between the seats), the station's hall (locker 17, the people who wait, the big clock) and a front door that
    /// opens the way a door is opened for somebody who has knocked.
    /// </summary>
    public partial class StoryStage
    {
        [SerializeField] GameObject car;
        [SerializeField] GameObject station;

        const float LockerWide = 100f, LockerSeconds = 0.75f;
        /// <summary>How far he opens the front door for a stranger, as a part of <see cref="DoorAngle"/>, and how long he takes.</summary>
        const float DoorAjar = 0.8f, DoorSeconds = 1.5f;
        static readonly Vector3 WheelAxis = new Vector3(-0.906f, 0.423f, 0f);

        Renderer[] carCity;
        Transform wheel, leaf, locker;
        Quaternion wheelStill, leafStill, lockerShut;
        Renderer workPhone;
        float carTime, carNow = 1f;
        float lockerTime = -1f;
        bool lockerOpens, doorSlow, guestOn;
        Light guest;
        const float GuestFull = 1.5f;
        readonly List<(Transform t, Quaternion still, Vector3 at)> crowd = new List<(Transform, Quaternion, Vector3)>();
        float crowdTime;

        bool AtStation => Place == StoryPlace.Station;

        void PrepareStation()
        {
            carCity = new[] { "City_CarL", "City_CarR" }.Select(Find).Where(t => t != null).Select(t => t.GetComponent<Renderer>()).ToArray();
            wheel = Find("WHEEL_Car");
            if (wheel != null)
                wheelStill = wheel.rotation;
            leaf = Find("FRESH_Leaf");
            if (leaf != null)
                leafStill = leaf.rotation;
            workPhone = Find("SecondPhone_Screen")?.GetComponent<Renderer>();
            locker = Find("DOOR_Locker17");
            if (locker != null)
                lockerShut = locker.rotation;
            guest = Find("NIGHT_GuestLight")?.GetComponent<Light>();
            foreach (char key in "abcdef")
                if (Find("Crowd_" + key) is Transform t)
                    crowd.Add((t, t.rotation, t.position));
        }

        /// <summary>The car, the hall and the lunch table as nobody has touched them yet.</summary>
        void ResetStation()
        {
            doorSlow = false;
            SetGuest(false);
            if (guest != null)
                guest.intensity = 0f;
            carNow = 1f;
            lockerTime = -1f;
            TurnLocker(0f);
            SetLocker(false, false);
            SetLunch(false);
            LightWorkPhone(false);
            foreach (string prop in new[] { "PROP_Coupons", "PROP_SecondPhone", "PROP_Files" })
                Find(prop)?.gameObject.SetActive(true);
        }

        /// <summary>His phone and the red letter lie on the break room's table.</summary>
        public void SetLunch(bool on)
        {
            Find("PROP_MyPhone")?.gameObject.SetActive(on);
            Find("PROP_RedLetter")?.gameObject.SetActive(on);
        }

        /// <summary>Somebody calls the phone between the seats.</summary>
        public void LightWorkPhone(bool on)
        {
            if (workPhone == null)
                return;
            workPhone.GetPropertyBlock(block);
            block.SetColor(BaseColor, on ? Color.white : new Color(0.07f, 0.07f, 0.1f));
            block.SetColor(EmissionColor, on ? new Color(0.8f, 0.8f, 0.8f) : Color.black);
            workPhone.SetPropertyBlock(block);
        }

        /// <summary>What lies in locker 17.</summary>
        public void SetLocker(bool phone, bool envelope)
        {
            Find("PROP_RingPhone")?.gameObject.SetActive(phone);
            Find("PROP_Envelope17")?.gameObject.SetActive(envelope);
        }

        public void OpenLocker(bool open = true)
        {
            lockerOpens = open;
            lockerTime = 0f;
        }

        void TurnLocker(float open)
        {
            if (locker != null)
                locker.rotation = Quaternion.AngleAxis(-LockerWide * open, Vector3.up) * lockerShut;
        }

        /// <summary>The old lady's envelope, in Siwoo's arms or in hers.</summary>
        public void SetSiwoosEnvelope(bool on) => SetEnvelope("siwoo_out", on);

        public void SetLeesEnvelope(bool on) => SetEnvelope("lee", on);

        void SetEnvelope(string who, bool on)
        {
            var actor = Actor(who);
            if (actor == null)
                return;
            foreach (var t in actor.GetComponentsInChildren<Transform>(true))
                if (t.name == "Envelope")
                    t.gameObject.SetActive(on);
        }

        /// <summary>A few steps into the station's hall, past whoever stands in the way: from here he reads the board.</summary>
        public Vector3 InTheHall => Vector3.Lerp(Mark("eye_enter"), Mark("eye_siwoo"), 0.5f) + new Vector3(0f, 0f, -1.1f);

        /// <summary>At Siwoo's side before the lockers.</summary>
        public Vector3 BesideSiwoo => Mark("siwoo_st") + new Vector3(-0.5f, 0f, -0.6f);

        /// <summary>Before the kitchen's sink, under the window.</summary>
        public Vector3 SinkPlace => new Vector3(Mark("window").x - 0.5f, 0f, Mark("mom").z);

        /// <summary>How far the view across the alley moves aside for whoever stands before the door.</summary>
        const float AlleyAside = 0.85f;

        /// <summary>Where somebody stands who has knocked and waits before the door.</summary>
        public Vector3 GuestPlace => Mark("arin_door") + new Vector3(0.66f, 0f, 0f);

        /// <summary>The light of the flat falls on whoever stands before the door, and no snow between him and Doyun.</summary>
        public void SetGuest(bool on)
        {
            if (on != guestOn)
            {
                Find("NIGHT_SnowDoor_Near")?.gameObject.SetActive(!on);
                // A lit window across the alley would hang round his head like a picture frame.
                if (Find("Landing_View") is { } view)
                    view.position += new Vector3(0f, 0f, on ? AlleyAside : -AlleyAside);
            }
            guestOn = on;
        }

        /// <summary>He opens the front door himself, for somebody who has knocked.</summary>
        public void OpenDoorSlowly()
        {
            doorSlow = true;
            doorTime = 0f;
        }

        void TickStation(float dt)
        {
            if (guest != null)
                guest.intensity = Mathf.MoveTowards(guest.intensity, guestOn ? GuestFull : 0f, dt * 1.4f);
            if (Place == StoryPlace.Car)
                TickCar(dt);
            if (!AtStation)
                return;
            if (lockerTime >= 0f)
            {
                lockerTime += dt;
                float t = Mathf.SmoothStep(0f, 1f, lockerTime / LockerSeconds);
                TurnLocker(lockerOpens ? t : 1f - t);
                if (t >= 1f)
                    lockerTime = -1f;
            }
            if (Frozen)
                return;
            // They wait: from one foot to the other, a look at the board and back.
            crowdTime += dt;
            for (int i = 0; i < crowd.Count; i++)
            {
                var (t, still, at) = crowd[i];
                float turn = (Mathf.PerlinNoise(crowdTime * 0.22f, 3.3f + i * 7f) - 0.5f) * 34f;
                float lean = Mathf.Sin(crowdTime * 0.7f + i * 1.9f) * 0.8f;
                t.SetPositionAndRotation(at + Vector3.right * (lean * 0.006f), Quaternion.Euler(0f, turn, lean) * still);
            }
        }

        void TickCar(float dt)
        {
            carNow = Mathf.MoveTowards(carNow, BusSpeed, dt * 0.4f);
            carTime += dt * carNow;
            for (int i = 0; i < carCity.Length; i++)
            {
                carCity[i].GetPropertyBlock(block);
                block.SetVector(BaseMapSt, new Vector4(1f, 1f, Mathf.Repeat((i == 0 ? 1f : -1f) * carTime * 0.11f, 1f), 0f));
                carCity[i].SetPropertyBlock(block);
            }
            // Small corrections, as everybody makes them who drives; and what hangs from the mirror swings after the car.
            float steer = Mathf.PerlinNoise(carTime * 0.55f, 4.2f) - 0.5f;
            if (wheel != null)
                wheel.rotation = Quaternion.AngleAxis(steer * 15f, WheelAxis) * wheelStill;
            if (leaf != null)
                leaf.rotation = Quaternion.Euler(Mathf.Sin(carTime * 3.1f) * 2.6f + steer * 14f, 0f, Mathf.Sin(carTime * 2.3f + 0.8f) * 2.2f) * leafStill;
        }
    }
}
